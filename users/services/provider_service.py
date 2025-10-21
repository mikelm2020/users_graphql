from ..repositories.provider_repository import ProviderRepository
from ..repositories.user_repositoy import UserRepository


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
