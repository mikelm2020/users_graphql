"""Servicio para la gestión de perfiles"""

from typing import Any, Dict

from django.db import transaction

from ..models import Profile
from ..repositories.profile_repository import ProfileRepository
from ..repositories.user_repositoy import UserRepository


class ProfileService:
    """Servicio para operaciones CRUD de perfiles"""

    @staticmethod
    @transaction.atomic
    def create_profile(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Crea un nuevo perfil.

        Args:
            data: Diccionario con los datos del perfil
                - user_id: int (requerido)
                - ocupation: str (opcional)

        Returns:
            Dict con success, message y profile
        """
        try:
            user_id = data.get("user_id")
            ocupation = data.get("ocupation")

            # Validar campo requerido
            if not user_id:
                return {"success": False, "message": "El campo 'user_id' es requerido"}

            # Verificar que el usuario existe
            user = UserRepository.get_by_id(user_id)
            if not user:
                return {
                    "success": False,
                    "message": f"El usuario con ID {user_id} no existe",
                }

            # Verificar que no exista ya un perfil para este usuario
            if ProfileRepository.profile_exists(user_id):
                return {
                    "success": False,
                    "message": f"Ya existe un perfil para el usuario con ID {user_id}",
                }

            # CRUD: Crear el perfil
            profile = Profile.objects.create(user_id=user, ocupation=ocupation or "")

            return {
                "success": True,
                "message": "Perfil creado exitosamente",
                "profile": profile,
            }

        except Exception as e:
            return {"success": False, "message": f"Error al crear el perfil: {str(e)}"}

    @staticmethod
    @transaction.atomic
    def update_profile(user_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actualiza un perfil existente.

        Args:
            user_id: ID del usuario del perfil a actualizar
            data: Diccionario con los datos a actualizar
                - ocupation: str

        Returns:
            Dict con success, message y profile
        """
        try:
            # Consulta: Buscar el perfil
            profile = ProfileRepository.get_by_user_id(user_id)
            if not profile:
                return {"success": False, "message": "Perfil no encontrado"}

            # Extraer datos
            ocupation = data.get("ocupation")

            # CRUD: Actualizar
            if ocupation is not None:
                profile.ocupation = ocupation
                profile.save()

            return {
                "success": True,
                "message": "Perfil actualizado exitosamente",
                "profile": profile,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al actualizar el perfil: {str(e)}",
            }

    @staticmethod
    @transaction.atomic
    def delete_profile(user_id: int) -> Dict[str, Any]:
        """
        Elimina un perfil.

        Args:
            user_id: ID del usuario del perfil a eliminar

        Returns:
            Dict con success y message
        """
        try:
            # Consulta: Buscar el perfil
            profile = ProfileRepository.get_by_user_id(user_id)
            if not profile:
                return {"success": False, "message": "Perfil no encontrado"}

            # CRUD: Eliminar
            profile.delete()

            return {"success": True, "message": "Perfil eliminado exitosamente"}

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al eliminar el perfil: {str(e)}",
            }

    @staticmethod
    def get_profile_by_user_id(user_id: int) -> Dict[str, Any]:
        """Obtiene un perfil por ID de usuario"""
        profile = ProfileRepository.get_by_user_id(user_id)
        if profile:
            return {"success": True, "message": "Perfil encontrado", "profile": profile}
        return {"success": False, "message": "Perfil no encontrado"}

    @staticmethod
    def get_all_profiles() -> Dict[str, Any]:
        """Obtiene todos los perfiles"""
        try:
            profiles = ProfileRepository.get_all()
            return {
                "success": True,
                "message": f"Se encontraron {profiles.count()} perfiles",
                "profiles": profiles,
            }
        except Exception as e:
            return {"success": False, "message": f"Error al obtener perfiles: {str(e)}"}
