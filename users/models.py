from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.timezone import now
from django.utils.translation import gettext as _
from treebeard.al_tree import AL_Node

from abstracts.models import Traceable


class User(AbstractUser):
    username = models.CharField(max_length=255, blank=False, null=False, unique=True)
    email = models.CharField(max_length=255, unique=True)
    role_id = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="users",
        verbose_name="Rol",
    )
    name = models.CharField("Nombre(s)", max_length=255, blank=False, null=False)
    paternal_sure_name = models.CharField(
        "Apellido paterno", max_length=255, blank=False, null=False
    )
    maternal_sure_name = models.CharField(
        "Apellido materno", max_length=255, blank=False, null=False
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=now, blank=True)

    class Meta:
        verbose_name = _("Usuario")
        verbose_name_plural = _("Usuarios")

    def save(self, *args, **kwargs):
        # Primero guardamos el usuario
        is_new = self.pk is None
        super().save(*args, **kwargs)

        # Si es nuevo, creamos el perfil
        if is_new:
            Profile.objects.get_or_create(user_id=self)

    def __str__(self):
        return f"{self.username}"


class Profile(models.Model):
    user_id = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="user_profile", primary_key=True
    )
    ocupation = models.CharField("Ocupación", max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = _("Perfil")
        verbose_name_plural = _("Perfiles")

    def __str__(self):
        return f"{self.user_id.get_short_name} - {self.ocupation}"


class PermissionCategory(AL_Node):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    parent = models.ForeignKey(
        "self",
        related_name="children_set",
        on_delete=models.CASCADE,
        null=True,
        db_index=True,
    )

    node_order_by = ["name"]

    class Meta:
        verbose_name = "Categoría de permiso"
        verbose_name_plural = "Categorías de permisos"
        ordering = ["name"]

    def __str__(self):
        return self.name


class PermissionCategoryPermission(models.Model):
    category = models.ForeignKey(
        PermissionCategory,
        on_delete=models.CASCADE,
        related_name="category_permissions",
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="permission_categories",
    )
    label = models.CharField(max_length=100, blank=True)  # opcional (nombre amigable)

    class Meta:
        verbose_name = "Permiso asociado"
        verbose_name_plural = "Permisos asociados"
        unique_together = ("category", "permission")
        ordering = ["category", "id"]

    def __str__(self):
        return f"{self.category} → {self.label or self.permission.name}"


class Provider(Traceable):
    """Tabla para la entidad Provider"""

    name = models.CharField("Nombre", max_length=150, blank=False, null=False)
    kam = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name="providers",
        null=True,
        blank=True,
        limit_choices_to={"role_id__name": "Kam"},
    )

    rfc = models.CharField("RFC", max_length=13, unique=True, null=False, blank=False)
    company_name = models.CharField(
        "Razón Social", max_length=100, unique=True, null=False, blank=False
    )
    company_email = models.EmailField(
        "Email", max_length=150, unique=True, null=False, blank=False
    )

    class Meta:
        verbose_name = _("Proveedor")
        verbose_name_plural = _("Proveedores")

    def clean(self):
        """Validación personalizada para asegurar que el kam tenga el rol correcto"""
        super().clean()
        if self.kam:
            # Verifica si el usuario tiene un role_id asignado
            if not self.kam.role_id:
                raise ValidationError(
                    {"kam": _("El usuario seleccionado no tiene un rol asignado.")}
                )
            # Verifica que el rol sea "Kam"
            if self.kam.role_id.name != "Kam":
                raise ValidationError(
                    {
                        "kam": _(
                            f"El usuario debe tener el rol de Kam. "
                            f"Rol actual: {self.kam.role_id.name}"
                        )
                    }
                )

    def save(self, *args, **kwargs):
        """Ejecuta la validación antes de guardar"""
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.get_type_display()}"


class Mayorista(Traceable):
    """Tabla para la entidad Mayorista"""

    name = models.CharField("Nombre", max_length=150, blank=False, null=False)

    class Meta:
        verbose_name = _("Entidad Mayorista")
        verbose_name_plural = _("Entidades Mayoristas")

    def __str__(self):
        return f"{self.name}"


class UserAssociation(models.Model):
    """Tabla intermedia para los usuarios del Proveedor y de Mayoristas"""

    provider_id = models.ForeignKey(
        Provider,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Proveedor",
    )
    mayorista_id = models.ForeignKey(
        Mayorista,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Mayorista",
    )
    user_id = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        verbose_name="Usuario",
    )

    class Meta:
        verbose_name = _("Asociación de usuarios")
        verbose_name_plural = _("Asociaciones de usuarios")


class Warehouse(Traceable):
    provider_id = models.ForeignKey(Provider, on_delete=models.CASCADE)
    name = models.CharField("Nombre", max_length=150)
    addres_line1 = models.CharField("Domicilio 1", max_length=150)
    addres_line2 = models.CharField("Domicilio 2", max_length=150)
    city = models.CharField("Ciudad", max_length=150)
    state = models.CharField("Estado", max_length=150)
    zip_code = models.CharField("CP", max_length=5)
    country = models.CharField("País", max_length=150)
    latitude = models.DecimalField("Latitud", max_digits=10, decimal_places=2)
    longitude = models.DecimalField("Latitud", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = _("Almacen")
        verbose_name_plural = _("Almacenes")

    def __str__(self):
        return self.name
