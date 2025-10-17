"""Repositorio para perfiles - SOLO consultas"""

from typing import Optional

from ..models import Profile, User


class ProfileRepository:
    """Repositorio de perfiles - SOLO consultas a la base de datos"""

    @classmethod
    def get_by_user_id(cls, user_id: int) -> Optional[Profile]:
        """Obtiene un perfil por ID de usuario."""
        try:
            return Profile.objects.get(user_id=user_id)
        except Profile.DoesNotExist:
            return None

    @classmethod
    def get_by_user(cls, user: User) -> Optional[Profile]:
        """Obtiene un perfil por instancia de usuario."""
        try:
            return user.user_profile
        except Profile.DoesNotExist:
            return None

    @classmethod
    def get_all(cls):
        """Obtiene todos los perfiles."""
        return Profile.objects.select_related("user_id").all()

    @classmethod
    def profile_exists(cls, user_id: int) -> bool:
        """Verifica si existe un perfil para un usuario."""
        return Profile.objects.filter(user_id=user_id).exists()
