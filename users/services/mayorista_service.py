from ..repositories.mayorista_repository import MayoristaRepository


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
