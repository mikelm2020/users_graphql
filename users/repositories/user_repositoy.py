from typing import Optional

from django.contrib.auth.models import Group

# from django_otp.plugins.otp_totp.models import TOTPDevice
from users.models import User


class UserRepository:
    """Repositorio de usuario - SOLO consultas a la base de datos"""

    __model__ = User

    # ============================================
    # CONSULTAS DE USUARIOS
    # ============================================

    @classmethod
    def get_by_email(cls, email: str) -> Optional[User]:
        """Obtiene un usuario por email o None si no existe."""
        return cls.__model__.objects.filter(email=email).first()

    @classmethod
    def get_by_username(cls, username: str) -> Optional[User]:
        """Obtiene un usuario por username o None si no existe."""
        return cls.__model__.objects.filter(username=username).first()

    @classmethod
    def get_by_id(cls, user_id: int) -> Optional[User]:
        """Obtiene un usuario por ID o None si no existe."""
        return (
            cls.__model__.objects.select_related("role_id").filter(id=user_id).first()
        )

    @classmethod
    def get_all(cls):
        """Obtiene todos los usuarios."""
        return cls.__model__.objects.select_related("role_id").all()

    @classmethod
    def get_all_active(cls):
        """Obtiene todos los usuarios activos."""
        return cls.__model__.objects.filter(is_active=True).select_related("role_id")

    @classmethod
    def get_by_role_name(cls, role_name: str, active_only: bool = True):
        """Obtiene usuarios por nombre de rol."""
        query = cls.__model__.objects.filter(role_id__name=role_name)
        if active_only:
            query = query.filter(is_active=True)
        return query.select_related("role_id")

    @classmethod
    def get_by_role_kam(cls):
        """Obtiene usuarios con rol KAM activos."""
        return cls.get_by_role_name("Kam", active_only=True)

    # ============================================
    # VERIFICACIONES DE EXISTENCIA
    # ============================================

    @classmethod
    def username_exists(cls, username: str, exclude_id: Optional[int] = None) -> bool:
        """Verifica si un username ya existe."""
        query = cls.__model__.objects.filter(username=username)
        if exclude_id:
            query = query.exclude(id=exclude_id)
        return query.exists()

    @classmethod
    def email_exists(cls, email: str, exclude_id: Optional[int] = None) -> bool:
        """Verifica si un email ya existe."""
        query = cls.__model__.objects.filter(email=email)
        if exclude_id:
            query = query.exclude(id=exclude_id)
        return query.exists()

    # ============================================
    # CONSULTAS DE ROLES
    # ============================================

    @classmethod
    def get_role_by_id(cls, role_id: int) -> Optional[Group]:
        """Obtiene un rol por su ID."""
        try:
            return Group.objects.get(id=role_id)
        except Group.DoesNotExist:
            return None

    @classmethod
    def role_exists(cls, role_id: int) -> bool:
        """Verifica si un rol existe."""
        return Group.objects.filter(id=role_id).exists()

    # ============================================
    # CONSULTAS OTP
    # ============================================

    # @classmethod
    # def get_confirmed_otp_device(cls, user: User) -> Optional[TOTPDevice]:
    #     """Obtiene el dispositivo OTP confirmado del usuario."""
    #     return TOTPDevice.objects.filter(user=user, confirmed=True).first()

    # @classmethod
    # def get_unconfirmed_otp_device(cls, user: User) -> Optional[TOTPDevice]:
    #     """Obtiene el dispositivo OTP no confirmado del usuario."""
    #     return TOTPDevice.objects.filter(user=user, confirmed=False).first()

    # @classmethod
    # def get_or_create_unconfirmed_device(cls, user: User) -> Tuple[TOTPDevice, bool]:
    #     """Obtiene o crea un dispositivo OTP no confirmado."""
    #     device, created = TOTPDevice.objects.get_or_create(user=user, confirmed=False)
    #     return device, created

    # @classmethod
    # def verify_device_token(cls, device: TOTPDevice, token: str) -> bool:
    #     """Verifica un token OTP."""
    #     return device.verify_token(token)

    # @classmethod
    # def confirm_device(cls, device: TOTPDevice):
    #     """Confirma un dispositivo OTP."""
    #     device.confirmed = True
    #     device.save()
