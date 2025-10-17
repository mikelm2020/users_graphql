"""Servicio para la gestión de categorías de permisos"""

from typing import Any, Dict

from django.db import transaction

from ..models import PermissionCategory, PermissionCategoryPermission
from ..repositories.permission_repository import (
    PermissionCategoryPermissionRepository,
    PermissionCategoryRepository,
    PermissionRepository,
)


class PermissionCategoryService:
    """Servicio para operaciones CRUD de categorías de permisos"""

    @staticmethod
    @transaction.atomic
    def create_category(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Crea una nueva categoría de permisos.

        Args:
            data: Diccionario con los datos
                - name: str (requerido)
                - code: str (requerido)
                - parent_id: int (opcional)
                - is_active: bool (opcional)

        Returns:
            Dict con success, message y category
        """
        try:
            name = data.get("name")
            code = data.get("code")
            parent_id = data.get("parent_id")
            is_active = data.get("is_active", True)

            # Validar campos requeridos
            if not name:
                return {"success": False, "message": "El campo 'name' es requerido"}

            if not code:
                return {"success": False, "message": "El campo 'code' es requerido"}

            # Validar código único
            if PermissionCategoryRepository.code_exists(code):
                return {"success": False, "message": f"El código '{code}' ya existe"}

            # Validar padre si se proporciona
            parent = None
            if parent_id:
                parent = PermissionCategoryRepository.get_by_id(parent_id)
                if not parent:
                    return {
                        "success": False,
                        "message": f"La categoría padre con ID {parent_id} no existe",
                    }

            # CRUD: Crear la categoría usando treebeard
            if parent:
                category = parent.add_child(name=name, code=code, is_active=is_active)
            else:
                category = PermissionCategory.add_root(
                    name=name, code=code, is_active=is_active
                )

            return {
                "success": True,
                "message": "Categoría creada exitosamente",
                "category": category,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al crear la categoría: {str(e)}",
            }

    @staticmethod
    @transaction.atomic
    def update_category(category_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actualiza una categoría existente.

        Args:
            category_id: ID de la categoría a actualizar
            data: Diccionario con los datos a actualizar

        Returns:
            Dict con success, message y category
        """
        try:
            # Consulta: Buscar la categoría
            category = PermissionCategoryRepository.get_by_id(category_id)
            if not category:
                return {"success": False, "message": "Categoría no encontrada"}

            name = data.get("name")
            code = data.get("code")
            is_active = data.get("is_active")

            # Validar código único si se proporciona
            if code and PermissionCategoryRepository.code_exists(
                code, exclude_id=category_id
            ):
                return {"success": False, "message": f"El código '{code}' ya existe"}

            # CRUD: Actualizar campos
            if name:
                category.name = name
            if code:
                category.code = code
            if is_active is not None:
                category.is_active = is_active

            category.save()

            return {
                "success": True,
                "message": "Categoría actualizada exitosamente",
                "category": category,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al actualizar la categoría: {str(e)}",
            }

    @staticmethod
    @transaction.atomic
    def delete_category(category_id: int) -> Dict[str, Any]:
        """
        Elimina una categoría.

        Args:
            category_id: ID de la categoría a eliminar

        Returns:
            Dict con success y message
        """
        try:
            # Consulta: Buscar la categoría
            category = PermissionCategoryRepository.get_by_id(category_id)
            if not category:
                return {"success": False, "message": "Categoría no encontrada"}

            category_name = category.name

            # Verificar si tiene hijos
            children = PermissionCategoryRepository.get_children(category)
            if children.exists():
                return {
                    "success": False,
                    "message": f"No se puede eliminar la categoría '{category_name}' porque tiene subcategorías",
                }

            # CRUD: Eliminar
            category.delete()

            return {
                "success": True,
                "message": f"Categoría '{category_name}' eliminada exitosamente",
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al eliminar la categoría: {str(e)}",
            }

    @staticmethod
    def get_category_by_id(category_id: int) -> Dict[str, Any]:
        """Obtiene una categoría por ID"""
        category = PermissionCategoryRepository.get_by_id(category_id)
        if category:
            return {
                "success": True,
                "message": "Categoría encontrada",
                "category": category,
            }
        return {"success": False, "message": "Categoría no encontrada"}

    @staticmethod
    def get_all_categories() -> Dict[str, Any]:
        """Obtiene todas las categorías"""
        try:
            categories = PermissionCategoryRepository.get_all()
            return {
                "success": True,
                "message": f"Se encontraron {categories.count()} categorías",
                "categories": categories,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Error al obtener categorías: {str(e)}",
            }


class PermissionCategoryPermissionService:
    """Servicio para asignar permisos a categorías"""

    @staticmethod
    @transaction.atomic
    def assign_permission(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asigna un permiso a una categoría.

        Args:
            data: Diccionario con los datos
                - category_id: int (requerido)
                - permission_id: int (requerido)
                - label: str (opcional)

        Returns:
            Dict con success, message y assignment
        """
        try:
            category_id = data.get("category_id")
            permission_id = data.get("permission_id")
            label = data.get("label", "")

            # Validar campos requeridos
            if not category_id:
                return {
                    "success": False,
                    "message": "El campo 'category_id' es requerido",
                }

            if not permission_id:
                return {
                    "success": False,
                    "message": "El campo 'permission_id' es requerido",
                }

            # Validar que la categoría existe
            category = PermissionCategoryRepository.get_by_id(category_id)
            if not category:
                return {
                    "success": False,
                    "message": f"La categoría con ID {category_id} no existe",
                }

            # Validar que el permiso existe
            permission = PermissionRepository.get_permission_by_id(permission_id)
            if not permission:
                return {
                    "success": False,
                    "message": f"El permiso con ID {permission_id} no existe",
                }

            # Validar que no exista ya la relación
            if PermissionCategoryPermissionRepository.relation_exists(
                category_id, permission_id
            ):
                return {
                    "success": False,
                    "message": "Este permiso ya está asignado a esta categoría",
                }

            # CRUD: Crear la asignación
            assignment = PermissionCategoryPermission.objects.create(
                category=category, permission=permission, label=label
            )

            return {
                "success": True,
                "message": "Permiso asignado exitosamente",
                "assignment": assignment,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al asignar el permiso: {str(e)}",
            }

    @staticmethod
    @transaction.atomic
    def remove_permission(assignment_id: int) -> Dict[str, Any]:
        """
        Elimina la asignación de un permiso a una categoría.

        Args:
            assignment_id: ID de la asignación a eliminar

        Returns:
            Dict con success y message
        """
        try:
            # Consulta: Buscar la asignación
            assignment = PermissionCategoryPermissionRepository.get_by_id(assignment_id)
            if not assignment:
                return {"success": False, "message": "Asignación no encontrada"}

            # CRUD: Eliminar
            assignment.delete()

            return {
                "success": True,
                "message": "Permiso removido de la categoría exitosamente",
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error al remover el permiso: {str(e)}",
            }
