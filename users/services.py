# services.py
from django.contrib.auth import get_user_model
from django.db import transaction

from .repositories import (
    MayoristaRepository,
    ProfileRepository,
    ProviderRepository,
    RoleRepository,
    UserAssociationRepository,
    UserRepository,
)

User = get_user_model()


class UserService:
    """Servicio para lógica de negocio de usuarios"""

    @staticmethod
    def validate_user_uniqueness(username: str, email: str) -> dict:
        """
        Valida que username y email sean únicos

        Returns:
            dict: {'success': bool, 'message': str}
        """
        if UserRepository.exists_by_username(username):
            return {"success": False, "message": f"El username '{username}' ya existe"}

        if UserRepository.exists_by_email(email):
            return {"success": False, "message": f"El email '{email}' ya existe"}

        return {"success": True, "message": "Validación exitosa"}

    @staticmethod
    def create_base_user(
        username: str,
        email: str,
        password: str,
        name: str,
        paternal_sure_name: str,
        maternal_sure_name: str,
        role=None,
    ) -> dict:
        """
        Crea un usuario base

        Returns:
            dict: {'success': bool, 'message': str, 'user': User}
        """
        try:
            user = UserRepository.create(
                username=username,
                email=email,
                password=password,
                name=name,
                paternal_sure_name=paternal_sure_name,
                maternal_sure_name=maternal_sure_name,
                role=role,
                is_active=True,
            )
            return {
                "success": True,
                "message": "Usuario creado exitosamente",
                "user": user,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error al crear usuario: {str(e)}",
                "user": None,
            }

    @staticmethod
    def update_user_profile_ocupation(user, ocupation: str) -> dict:
        """
        Actualiza la ocupación del perfil del usuario

        Returns:
            dict: {'success': bool, 'message': str}
        """
        if not ocupation:
            return {"success": True, "message": "No hay ocupación para actualizar"}

        try:
            profile = ProfileRepository.get_by_user_id(user.id)
            if profile:
                ProfileRepository.update(profile, ocupation)
                return {"success": True, "message": "Perfil actualizado exitosamente"}
            return {"success": False, "message": "Perfil no encontrado"}
        except Exception as e:
            return {
                "success": False,
                "message": f"Error al actualizar perfil: {str(e)}",
            }

    @staticmethod
    def validate_role_exists_and_matches(role_id: int, expected_role_name: str) -> dict:
        """
        Valida que un rol exista y coincida con el nombre esperado

        Returns:
            dict: {'success': bool, 'message': str, 'role': Group}
        """
        role = RoleRepository.get_by_id(role_id)

        if not role:
            return {
                "success": False,
                "message": f"No se encontró el rol con ID {role_id}",
                "role": None,
            }

        if role.name != expected_role_name:
            return {
                "success": False,
                "message": f"El rol seleccionado debe ser '{expected_role_name}', no '{role.name}'",
                "role": None,
            }

        return {"success": True, "message": "Rol válido", "role": role}


class ProviderService:
    """Servicio para lógica de negocio de proveedores"""

    @staticmethod
    def get_existing_provider(provider_id: int) -> dict:
        """
        Obtiene un proveedor existente

        Returns:
            dict: {'success': bool, 'message': str, 'provider': Provider}
        """
        provider = ProviderRepository.get_by_id(provider_id)

        if not provider:
            return {
                "success": False,
                "message": f"No se encontró el proveedor con ID {provider_id}",
                "provider": None,
            }

        return {
            "success": True,
            "message": "Proveedor encontrado",
            "provider": provider,
        }

    @staticmethod
    def validate_new_provider_data(
        rfc: str, company_name: str, company_email: str
    ) -> dict:
        """
        Valida que los datos del proveedor sean únicos

        Returns:
            dict: {'success': bool, 'message': str}
        """
        if ProviderRepository.exists_by_rfc(rfc):
            return {
                "success": False,
                "message": f"Ya existe un proveedor con el RFC '{rfc}'",
            }

        if ProviderRepository.exists_by_company_name(company_name):
            return {
                "success": False,
                "message": f"Ya existe un proveedor con la razón social '{company_name}'",
            }

        if ProviderRepository.exists_by_company_email(company_email):
            return {
                "success": False,
                "message": f"Ya existe un proveedor con el email '{company_email}'",
            }

        return {"success": True, "message": "Datos del proveedor válidos"}

    @staticmethod
    def validate_kam_user(kam_id: int) -> dict:
        """
        Valida que el KAM exista y tenga el rol correcto

        Returns:
            dict: {'success': bool, 'message': str, 'kam': User}
        """
        if not kam_id:
            return {"success": True, "message": "No se proporcionó KAM", "kam": None}

        kam = UserRepository.get_by_id(kam_id)

        if not kam:
            return {
                "success": False,
                "message": f"No se encontró el usuario KAM con ID {kam_id}",
                "kam": None,
            }

        if not kam.role_id or kam.role_id.name != "Kam":
            return {
                "success": False,
                "message": "El KAM seleccionado no tiene el rol 'Kam'",
                "kam": None,
            }

        return {"success": True, "message": "KAM válido", "kam": kam}

    @staticmethod
    def create_new_provider(
        name: str, rfc: str, company_name: str, company_email: str, status: str, kam
    ) -> dict:
        """
        Crea un nuevo proveedor

        Returns:
            dict: {'success': bool, 'message': str, 'provider': Provider}
        """
        try:
            provider = ProviderRepository.create(
                name=name,
                rfc=rfc,
                company_name=company_name,
                company_email=company_email,
                status=status,
                kam=kam,
            )
            return {
                "success": True,
                "message": f"Proveedor '{name}' creado exitosamente",
                "provider": provider,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error al crear proveedor: {str(e)}",
                "provider": None,
            }


class MayoristaService:
    """Servicio para lógica de negocio de mayoristas"""

    @staticmethod
    def get_existing_mayorista(mayorista_id: int) -> dict:
        """
        Obtiene un mayorista existente

        Returns:
            dict: {'success': bool, 'message': str, 'mayorista': Mayorista}
        """
        mayorista = MayoristaRepository.get_by_id(mayorista_id)

        if not mayorista:
            return {
                "success": False,
                "message": f"No se encontró el mayorista con ID {mayorista_id}",
                "mayorista": None,
            }

        return {
            "success": True,
            "message": "Mayorista encontrado",
            "mayorista": mayorista,
        }

    @staticmethod
    def get_default_mayorista() -> dict:
        """
        Obtiene el mayorista por defecto si solo hay uno

        Returns:
            dict: {'success': bool, 'message': str, 'mayorista': Mayorista}
        """
        mayoristas = MayoristaRepository.get_all()

        if len(mayoristas) == 0:
            return {
                "success": False,
                "message": "No hay mayoristas registrados en el sistema",
                "mayorista": None,
            }

        if len(mayoristas) == 1:
            return {
                "success": True,
                "message": "Mayorista por defecto encontrado",
                "mayorista": mayoristas[0],
            }

        return {
            "success": False,
            "message": "Hay múltiples mayoristas, debe especificar uno",
            "mayorista": None,
        }


class UserAssociationService:
    """Servicio para lógica de negocio de asociaciones"""

    @staticmethod
    def create_provider_association(user, provider) -> dict:
        """
        Crea una asociación usuario-proveedor

        Returns:
            dict: {'success': bool, 'message': str, 'association': UserAssociation}
        """
        try:
            association = UserAssociationRepository.create_provider_association(
                user, provider
            )
            return {
                "success": True,
                "message": "Asociación usuario-proveedor creada",
                "association": association,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error al crear asociación: {str(e)}",
                "association": None,
            }

    @staticmethod
    def create_mayorista_association(user, mayorista) -> dict:
        """
        Crea una asociación usuario-mayorista

        Returns:
            dict: {'success': bool, 'message': str, 'association': UserAssociation}
        """
        try:
            association = UserAssociationRepository.create_mayorista_association(
                user, mayorista
            )
            return {
                "success": True,
                "message": "Asociación usuario-mayorista creada",
                "association": association,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error al crear asociación: {str(e)}",
                "association": None,
            }


class ProviderUserCreationService:
    """Servicio orquestador para crear usuarios de tipo PROVEEDOR"""

    @staticmethod
    @transaction.atomic
    def create_user_with_existing_provider(provider_id: int, user_data: dict) -> dict:
        """
        Crea usuario asociado a proveedor existente

        Returns:
            dict: {
                'success': bool,
                'message': str,
                'user': User,
                'provider': Provider,
                'mayorista': None
            }
        """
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

        # Crear usuario
        user_result = UserService.create_base_user(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            name=user_data["name"],
            paternal_sure_name=user_data["paternal_sure_name"],
            maternal_sure_name=user_data["maternal_sure_name"],
            role=None,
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
        """
        Crea usuario Y proveedor nuevo

        Returns:
            dict: {
                'success': bool,
                'message': str,
                'user': User,
                'provider': Provider,
                'mayorista': None
            }
        """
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

        # Crear usuario
        user_result = UserService.create_base_user(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            name=user_data["name"],
            paternal_sure_name=user_data["paternal_sure_name"],
            maternal_sure_name=user_data["maternal_sure_name"],
            role=None,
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
        """
        Crea usuario Admin Mayorista

        Returns:
            dict: {
                'success': bool,
                'message': str,
                'user': User,
                'provider': None,
                'mayorista': Mayorista
            }
        """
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

        # Crear usuario
        user_result = UserService.create_base_user(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            name=user_data["name"],
            paternal_sure_name=user_data["paternal_sure_name"],
            maternal_sure_name=user_data["maternal_sure_name"],
            role=role,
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
