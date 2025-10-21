"""Servicio para la gestión de usuarios"""

from typing import Any, Dict

from django.db import transaction

from ..models import User
from ..repositories.user_repositoy import UserRepository
from ..services.mayorista_service import MayoristaService
from ..services.provider_service import ProviderService
from ..services.user_association_service import UserAssociationService


class UserService:
    """Servicio para operaciones CRUD de usuarios"""

    @staticmethod
    @transaction.atomic
    def create_user(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Crea un nuevo usuario.

        Args:
            data: Diccionario con los datos del usuario
                - username: str (requerido)
                - email: str (requerido)
                - password: str (requerido)
                - name: str (requerido)
                - paternal_sure_name: str (requerido)
                - maternal_sure_name: str (requerido)
                - role_id: int (opcional)
                - is_active: bool (opcional, default: True)

        Returns:
            Dict con success, message y user
        """
        try:
            # Extraer datos
            username = data.get("username")
            email = data.get("email")
            password = data.get("password")
            name = data.get("name")
            paternal_sure_name = data.get("paternal_sure_name")
            maternal_sure_name = data.get("maternal_sure_name")
            role_id = data.get("role_id")
            is_active = data.get("is_active", True)

            # Validar campos requeridos
            if not username:
                return {"success": False, "message": "El campo 'username' es requerido"}

            if not email:
                return {"success": False, "message": "El campo 'email' es requerido"}

            if not password:
                return {"success": False, "message": "El campo 'password' es requerido"}

            if not name:
                return {"success": False, "message": "El campo 'name' es requerido"}

            if not paternal_sure_name:
                return {
                    "success": False,
                    "message": "El campo 'paternal_sure_name' es requerido",
                }

            if not maternal_sure_name:
                return {
                    "success": False,
                    "message": "El campo 'maternal_sure_name' es requerido",
                }

            # Validar username único
            if UserRepository.username_exists(username):
                return {
                    "success": False,
                    "message": f"El username '{username}' ya está en uso",
                }

            # Validar email único
            if UserRepository.email_exists(email):
                return {
                    "success": False,
                    "message": f"El email '{email}' ya está registrado",
                }

            # Validar y obtener rol
            role = None
            if role_id:
                role = UserRepository.get_role_by_id(role_id)
                if not role:
                    return {
                        "success": False,
                        "message": f"El rol con ID {role_id} no existe",
                    }

            # CRUD: Crear el usuario
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                name=name,
                paternal_sure_name=paternal_sure_name,
                maternal_sure_name=maternal_sure_name,
                is_active=is_active,
            )

            # Asignar rol si fue proporcionado
            if role:
                user.role_id = role
                user.save()

            return {
                "success": True,
                "message": "Usuario creado exitosamente",
                "user": user,
            }

        except Exception as e:
            return {"success": False, "message": f"Error al crear el usuario: {str(e)}"}

    @staticmethod
    @transaction.atomic
    def update_user(user_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actualiza un usuario existente.

        Args:
            user_id: ID del usuario a actualizar
            data: Diccionario con los datos a actualizar

        Returns:
            Dict con success, message y user
        """
        try:
            # Consulta: Buscar el usuario
            user = UserRepository.get_by_id(user_id)
            if not user:
                return {"success": False, "message": "Usuario no encontrado"}

            # Validar username único si se está actualizando
            username = data.get("username")
            if username:
                if UserRepository.username_exists(username, exclude_id=user_id):
                    return {
                        "success": False,
                        "message": f"El username '{username}' ya está en uso",
                    }

            # Validar email único si se está actualizando
            email = data.get("email")
            if email:
                if UserRepository.email_exists(email, exclude_id=user_id):
                    return {
                        "success": False,
                        "message": f"El email '{email}' ya está registrado",
                    }

            # Validar rol si fue proporcionado
            role_id = data.get("role_id")
            if role_id:
                role = UserRepository.get_role_by_id(role_id)
                if not role:
                    return {
                        "success": False,
                        "message": f"El rol con ID {role_id} no existe",
                    }
                user.role_id = role

            # CRUD: Actualizar campos
            if username:
                user.username = username
            if email:
                user.email = email
            if data.get("paternal_sure_name"):
                user.paternal_sure_name = data["paternal_sure_name"]
            if data.get("maternal_sure_name"):
                user.maternal_sure_name = data["maternal_sure_name"]
            if data.get("is_active") is not None:
                user.is_active = data["is_active"]

            # Cambiar password si fue proporcionado
            if data.get("password"):
                user.set_password(data["password"])

            user.save()

            return {
                "success": True,
                "message": "Usuario actualizado exitosamente",
                "user": user,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al actualizar el usuario: {str(e)}",
            }

    @staticmethod
    @transaction.atomic
    def delete_user(user_id: int) -> Dict[str, Any]:
        """
        Elimina un usuario.

        Args:
            user_id: ID del usuario a eliminar

        Returns:
            Dict con success y message
        """
        try:
            # Consulta: Buscar el usuario
            user = UserRepository.get_by_id(user_id)
            if not user:
                return {"success": False, "message": "Usuario no encontrado"}

            username = user.username

            # CRUD: Eliminar
            user.delete()

            return {
                "success": True,
                "message": f"Usuario '{username}' eliminado exitosamente",
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al eliminar el usuario: {str(e)}",
            }

    @staticmethod
    def get_user_by_id(user_id: int) -> Dict[str, Any]:
        """Obtiene un usuario por ID"""
        user = UserRepository.get_by_id(user_id)
        if user:
            return {"success": True, "message": "Usuario encontrado", "user": user}
        return {"success": False, "message": "Usuario no encontrado"}

    @staticmethod
    def get_user_by_username(username: str) -> Dict[str, Any]:
        """Obtiene un usuario por username"""
        user = UserRepository.get_by_username(username)
        if user:
            return {"success": True, "message": "Usuario encontrado", "user": user}
        return {"success": False, "message": "Usuario no encontrado"}

    @staticmethod
    def get_user_by_email(email: str) -> Dict[str, Any]:
        """Obtiene un usuario por email"""
        user = UserRepository.get_by_email(email)
        if user:
            return {"success": True, "message": "Usuario encontrado", "user": user}
        return {"success": False, "message": "Usuario no encontrado"}

    @staticmethod
    def get_all_users() -> Dict[str, Any]:
        """Obtiene todos los usuarios"""
        try:
            users = UserRepository.get_all()
            return {
                "success": True,
                "message": f"Se encontraron {users.count()} usuarios",
                "users": users,
            }
        except Exception as e:
            return {"success": False, "message": f"Error al obtener usuarios: {str(e)}"}


class ProviderUserCreationService:
    """Servicio orquestador para crear usuarios de tipo PROVEEDOR"""

    @staticmethod
    @transaction.atomic
    def create_user_with_existing_provider(provider_id: int, user_data: dict) -> dict:
        """Crea usuario asociado a proveedor existente"""
        # Validar unicidad del usuario
        validation = UserService.validate_user_uniqueness(
            user_data["username"], user_data["email"]
        )
        if not validation["success"]:
            return {
                "success": False,
                "message": validation["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        # Obtener proveedor
        provider_result = ProviderService.get_existing_provider(provider_id)
        if not provider_result["success"]:
            return {
                "success": False,
                "message": provider_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        provider = provider_result["provider"]

        # Crear usuario (sin rol para proveedores)
        user_result = UserService.create_base_user(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            name=user_data["name"],
            paternal_sure_name=user_data["paternal_sure_name"],
            maternal_sure_name=user_data["maternal_sure_name"],
            role=None,  # ✅ Proveedores no tienen rol
        )

        if not user_result["success"]:
            return {
                "success": False,
                "message": user_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        user = user_result["user"]

        # Actualizar perfil
        UserService.update_user_profile_ocupation(user, user_data.get("ocupation"))

        # Crear asociación
        association_result = UserAssociationService.create_provider_association(
            user, provider
        )
        if not association_result["success"]:
            return {
                "success": False,
                "message": association_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        return {
            "success": True,
            "message": f"Usuario '{user.username}' creado y asociado al proveedor '{provider.name}'",
            "user": user,
            "provider": provider,
            "mayorista": None,
        }

    @staticmethod
    @transaction.atomic
    def create_user_with_new_provider(provider_data: dict, user_data: dict) -> dict:
        """Crea usuario Y proveedor nuevo"""
        # Validar unicidad del usuario
        user_validation = UserService.validate_user_uniqueness(
            user_data["username"], user_data["email"]
        )
        if not user_validation["success"]:
            return {
                "success": False,
                "message": user_validation["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        # Validar datos del proveedor
        provider_validation = ProviderService.validate_new_provider_data(
            provider_data["rfc"],
            provider_data["company_name"],
            provider_data["company_email"],
        )
        if not provider_validation["success"]:
            return {
                "success": False,
                "message": provider_validation["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        # Validar KAM
        kam_result = ProviderService.validate_kam_user(provider_data.get("kam_id"))
        if not kam_result["success"] and provider_data.get("kam_id"):
            return {
                "success": False,
                "message": kam_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        kam = kam_result.get("kam")

        # Crear proveedor
        provider_result = ProviderService.create_new_provider(
            name=provider_data["name"],
            rfc=provider_data["rfc"],
            company_name=provider_data["company_name"],
            company_email=provider_data["company_email"],
            status=provider_data.get("status", "activo"),
            kam=kam,
        )

        if not provider_result["success"]:
            return {
                "success": False,
                "message": provider_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        provider = provider_result["provider"]

        # Crear usuario (sin rol para proveedores)
        user_result = UserService.create_base_user(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            name=user_data["name"],
            paternal_sure_name=user_data["paternal_sure_name"],
            maternal_sure_name=user_data["maternal_sure_name"],
            role=None,  # ✅ Proveedores no tienen rol
        )

        if not user_result["success"]:
            return {
                "success": False,
                "message": user_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        user = user_result["user"]

        # Actualizar perfil
        UserService.update_user_profile_ocupation(user, user_data.get("ocupation"))

        # Crear asociación
        association_result = UserAssociationService.create_provider_association(
            user, provider
        )
        if not association_result["success"]:
            return {
                "success": False,
                "message": association_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        return {
            "success": True,
            "message": f"Proveedor '{provider.name}' y usuario '{user.username}' creados exitosamente",
            "user": user,
            "provider": provider,
            "mayorista": None,
        }


class MayoristaUserCreationService:
    """Servicio orquestador para crear usuarios de tipo ADMIN MAYORISTA"""

    @staticmethod
    @transaction.atomic
    def create_admin_mayorista_user(
        role_id: int, user_data: dict, mayorista_id: int = None
    ) -> dict:
        """Crea usuario Admin Mayorista"""
        # Validar unicidad del usuario
        user_validation = UserService.validate_user_uniqueness(
            user_data["username"], user_data["email"]
        )
        if not user_validation["success"]:
            return {
                "success": False,
                "message": user_validation["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        # Validar rol
        role_result = UserService.validate_role_exists_and_matches(
            role_id, "Admin Mayorista"
        )
        if not role_result["success"]:
            return {
                "success": False,
                "message": role_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        role = role_result["role"]

        # Obtener mayorista
        if mayorista_id:
            mayorista_result = MayoristaService.get_existing_mayorista(mayorista_id)
        else:
            mayorista_result = MayoristaService.get_default_mayorista()

        if not mayorista_result["success"]:
            return {
                "success": False,
                "message": mayorista_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        mayorista = mayorista_result["mayorista"]

        # Crear usuario (CON rol para admin mayorista)
        user_result = UserService.create_base_user(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            name=user_data["name"],
            paternal_sure_name=user_data["paternal_sure_name"],
            maternal_sure_name=user_data["maternal_sure_name"],
            role=role,  # ✅ Admin Mayorista SÍ tiene rol
        )

        if not user_result["success"]:
            return {
                "success": False,
                "message": user_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        user = user_result["user"]

        # Actualizar perfil
        UserService.update_user_profile_ocupation(user, user_data.get("ocupation"))

        # Crear asociación
        association_result = UserAssociationService.create_mayorista_association(
            user, mayorista
        )
        if not association_result["success"]:
            return {
                "success": False,
                "message": association_result["message"],
                "user": None,
                "provider": None,
                "mayorista": None,
            }

        return {
            "success": True,
            "message": f"Usuario Admin Mayorista '{user.username}' creado y asociado a '{mayorista.name}'",
            "user": user,
            "provider": None,
            "mayorista": mayorista,
        }
