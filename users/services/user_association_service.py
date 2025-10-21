from ..repositories.user_association_repository import UserAssociationRepository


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
