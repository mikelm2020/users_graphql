"""Servicio para la gestion de grupos/roles"""

from typing import Any, Dict

from django.contrib.auth.models import Group
from django.db import transaction


class GroupService:
    """Servicio para operaciones CRUD de grupos/roles"""

    @staticmethod
    @transaction.atomic
    def create_group(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Crea un nuevo grupo/rol.

        Args:
            data: Diccionario con los datos del grupo
                - name: str (requerido)

        Returns:
            Dict con success, message y group
        """
        try:
            name = data.get("name")

            # Validar campo requerido
            if not name:
                return {"success": False, "message": "El campo 'name' es requerido"}

            # Validar que el nombre sea unico
            if Group.objects.filter(name=name).exists():
                return {"success": False, "message": f"El grupo '{name}' ya existe"}

            # CRUD: Crear el grupo
            group = Group.objects.create(name=name)

            return {
                "success": True,
                "message": "Grupo creado exitosamente",
                "group": group,
            }

        except Exception as e:
            return {"success": False, "message": f"Error al crear el grupo: {str(e)}"}

    @staticmethod
    @transaction.atomic
    def update_group(group_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actualiza un grupo existente.

        Args:
            group_id: ID del grupo a actualizar
            data: Diccionario con los datos a actualizar
                - name: str

        Returns:
            Dict con success, message y group
        """
        try:
            # Consulta: Buscar el grupo
            try:
                group = Group.objects.get(id=group_id)
            except Group.DoesNotExist:
                return {"success": False, "message": "Grupo no encontrado"}

            name = data.get("name")

            # Validar nombre unico si se proporciona
            if name:
                if Group.objects.filter(name=name).exclude(id=group_id).exists():
                    return {"success": False, "message": f"El grupo '{name}' ya existe"}

                # CRUD: Actualizar
                group.name = name
                group.save()

            return {
                "success": True,
                "message": "Grupo actualizado exitosamente",
                "group": group,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al actualizar el grupo: {str(e)}",
            }

    @staticmethod
    @transaction.atomic
    def delete_group(group_id: int) -> Dict[str, Any]:
        """
        Elimina un grupo.

        Args:
            group_id: ID del grupo a eliminar

        Returns:
            Dict con success y message
        """
        try:
            # Consulta: Buscar el grupo
            try:
                group = Group.objects.get(id=group_id)
            except Group.DoesNotExist:
                return {"success": False, "message": "Grupo no encontrado"}

            group_name = group.name

            # CRUD: Eliminar
            group.delete()

            return {
                "success": True,
                "message": f"Grupo '{group_name}' eliminado exitosamente",
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al eliminar el grupo: {str(e)}",
            }

    @staticmethod
    def get_group_by_id(group_id: int) -> Dict[str, Any]:
        """Obtiene un grupo por ID"""
        try:
            group = Group.objects.get(id=group_id)
            return {"success": True, "message": "Grupo encontrado", "group": group}
        except Group.DoesNotExist:
            return {"success": False, "message": "Grupo no encontrado"}

    @staticmethod
    def get_all_groups() -> Dict[str, Any]:
        """Obtiene todos los grupos"""
        try:
            groups = Group.objects.all()
            return {
                "success": True,
                "message": f"Se encontraron {groups.count()} grupos",
                "groups": groups,
            }
        except Exception as e:
            return {"success": False, "message": f"Error al obtener grupos: {str(e)}"}
