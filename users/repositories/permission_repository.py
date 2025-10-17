"""Repositorio para permisos y categorías - SOLO consultas"""

from typing import Optional

from django.contrib.auth.models import Permission

from ..models import PermissionCategory, PermissionCategoryPermission


class PermissionRepository:
    """Repositorio de permisos - SOLO consultas"""

    @classmethod
    def get_permission_by_id(cls, permission_id: int) -> Optional[Permission]:
        """Obtiene un permiso por ID."""
        try:
            return Permission.objects.get(id=permission_id)
        except Permission.DoesNotExist:
            return None

    @classmethod
    def get_all_permissions(cls):
        """Obtiene todos los permisos."""
        return Permission.objects.all()

    @classmethod
    def permission_exists(cls, permission_id: int) -> bool:
        """Verifica si un permiso existe."""
        return Permission.objects.filter(id=permission_id).exists()


class PermissionCategoryRepository:
    """Repositorio de categorías de permisos - SOLO consultas"""

    @classmethod
    def get_by_id(cls, category_id: int) -> Optional[PermissionCategory]:
        """Obtiene una categoría por ID."""
        try:
            return PermissionCategory.objects.get(id=category_id)
        except PermissionCategory.DoesNotExist:
            return None

    @classmethod
    def get_by_code(cls, code: str) -> Optional[PermissionCategory]:
        """Obtiene una categoría por código."""
        return PermissionCategory.objects.filter(code=code).first()

    @classmethod
    def get_all(cls):
        """Obtiene todas las categorías."""
        return PermissionCategory.objects.all()

    @classmethod
    def get_root_categories(cls):
        """Obtiene las categorías raíz (sin padre)."""
        return PermissionCategory.get_root_nodes()

    @classmethod
    def code_exists(cls, code: str, exclude_id: Optional[int] = None) -> bool:
        """Verifica si un código ya existe."""
        query = PermissionCategory.objects.filter(code=code)
        if exclude_id:
            query = query.exclude(id=exclude_id)
        return query.exists()

    @classmethod
    def get_children(cls, category: PermissionCategory):
        """Obtiene los hijos de una categoría."""
        return category.get_children()

    @classmethod
    def get_descendants(cls, category: PermissionCategory):
        """Obtiene todos los descendientes de una categoría."""
        return category.get_descendants()


class PermissionCategoryPermissionRepository:
    """Repositorio para la relación categoría-permiso - SOLO consultas"""

    @classmethod
    def get_by_id(cls, id: int) -> Optional[PermissionCategoryPermission]:
        """Obtiene una relación por ID."""
        try:
            return PermissionCategoryPermission.objects.get(id=id)
        except PermissionCategoryPermission.DoesNotExist:
            return None

    @classmethod
    def get_by_category_and_permission(
        cls, category_id: int, permission_id: int
    ) -> Optional[PermissionCategoryPermission]:
        """Obtiene una relación por categoría y permiso."""
        return PermissionCategoryPermission.objects.filter(
            category_id=category_id, permission_id=permission_id
        ).first()

    @classmethod
    def get_by_category(cls, category_id: int):
        """Obtiene todas las relaciones de una categoría."""
        return PermissionCategoryPermission.objects.filter(
            category_id=category_id
        ).select_related("permission", "category")

    @classmethod
    def relation_exists(cls, category_id: int, permission_id: int) -> bool:
        """Verifica si ya existe la relación."""
        return PermissionCategoryPermission.objects.filter(
            category_id=category_id, permission_id=permission_id
        ).exists()

    @classmethod
    def get_all(cls):
        """Obtiene todas las relaciones."""
        return PermissionCategoryPermission.objects.select_related(
            "category", "permission"
        ).all()
