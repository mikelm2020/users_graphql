"""Mutaciones de GraphQL para usuarios, perfiles, grupos y permisos"""

import graphene

from .base_mutation import BaseMutation
from .services.group_service import GroupService
from .services.permission_service import (
    PermissionCategoryPermissionService,
    PermissionCategoryService,
)
from .services.profile_service import ProfileService
from .services.user_service import MayoristaUserCreationService, UserService
from .types import (
    GroupInputType,
    GroupType,
    MayoristaType,
    PermissionCategoryInputType,
    PermissionCategoryPermissionInputType,
    PermissionCategoryPermissionType,
    PermissionCategoryType,
    ProfileInputType,
    ProfileType,
    ProviderInputType,
    ProviderOptionEnum,
    ProviderType,
    TypeofUserEnum,
    UserInputType,
    UserType,
)

# ============================================
# MUTACIONES DE USUARIOS
# ============================================


class CreateUser(BaseMutation):
    """Mutación para crear un usuario"""

    class Arguments:
        user_data = UserInputType(required=True)
        user_type = TypeofUserEnum(required=True)

        # Para tipo "provider" - OPCIONALES
        provider_option = ProviderOptionEnum(required=False)  # Enum en lugar de String
        provider_id = graphene.ID(required=False)
        provider_data = ProviderInputType(required=False)

        # Para tipo "mayorista" - OPCIONALES
        role_id = graphene.ID(required=False)
        mayorista_id = graphene.ID(required=False)

    user = graphene.Field(UserType)
    provider = graphene.Field(ProviderType)
    mayorista = graphene.Field(MayoristaType)

    @classmethod
    def mutate(cls, root, info, user_type, user_data, **kwargs):
        data = {
            "username": user_data.username,
            "email": user_data.email,
            "password": user_data.password,
            "name": user_data.name,
            "paternal_sure_name": user_data.paternal_sure_name,
            "maternal_sure_name": user_data.maternal_sure_name,
            "role_id": user_data.get("role_id"),
            "is_active": user_data.get("is_active", True),
        }

        if user_type == TypeofUserEnum.TYPE_PROVIDER:
            provider_option = kwargs.get("provider_option")

            if not provider_option:
                result = {
                    "success": False,
                    "message": "Debe especificar una opción (nuevo o existente)",
                    "user": None,
                }
                return cls.build(result)

            # --- CASO 1A: Si el proveedor existe
            if provider_option == ProviderOptionEnum.OPTION_EXISTS:
                provider_id = kwargs("provider_id")

                if not provider_id:
                    result = {
                        "success": False,
                        "message": "Debe proporcionar el ID del proveedor existente",
                        "user": None,
                    }
                    return cls.build(result)

                result = result = (
                    UserService.ProviderUserCreationService.create_user_with_existing_provider(
                        provider_id=provider_id, user_data=data
                    )
                )
                return cls.build(result)
            elif provider_option == ProviderOptionEnum.OPTION_NEW:
                provider_data_input = kwargs.get("provider_data")

                if not provider_data_input:
                    result = {
                        "success": False,
                        "message": "Debe proporcionar los datos del nuevo proveedor",
                        "user": None,
                    }
                    return cls.build(result)
                provider_data_dict = {
                    "name": provider_data_input.name,
                    "kam": provider_data_input.kam,
                    "rfc": provider_data_input.rfc,
                    "company_name": provider_data_input.company_name,
                    "company_email": provider_data_input.company_email,
                }

                result = UserService.ProviderUserCreationService.create_user_with_new_provider(
                    provider_data=provider_data_dict, user_data=data
                )
                return cls.build(result)
        elif user_type == TypeofUserEnum.TYPE_MAYORISTA:
            # result = UserService.create_user(data)
            result = MayoristaUserCreationService.create_admin_mayorista_user(
                user_data=user_data, mayorista_id=1
            )
            return cls.build(result)


class UpdateUser(BaseMutation):
    """Mutación para actualizar un usuario"""

    class Arguments:
        id = graphene.Int(required=True)
        username = graphene.String(required=False)
        email = graphene.String(required=False)
        password = graphene.String(required=False)
        name = graphene.String(required=False)
        paternal_sure_name = graphene.String(required=False)
        maternal_sure_name = graphene.String(required=False)
        role_id = graphene.Int(required=False)
        is_active = graphene.Boolean(required=False)

    user = graphene.Field(UserType)

    @classmethod
    def mutate(cls, root, info, id, **kwargs):
        data = {k: v for k, v in kwargs.items() if v is not None}
        result = UserService.update_user(id, data)
        return cls.build(result)


class DeleteUser(BaseMutation):
    """Mutación para eliminar un usuario"""

    class Arguments:
        id = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, id):
        result = UserService.delete_user(id)
        return cls.build(result)


# ============================================
# MUTACIONES DE GRUPOS
# ============================================


class CreateGroup(BaseMutation):
    """Mutación para crear un grupo/rol"""

    class Arguments:
        input = GroupInputType(required=True)

    group = graphene.Field(GroupType)

    @classmethod
    def mutate(cls, root, info, input):
        data = {"name": input.name}
        result = GroupService.create_group(data)
        return cls.build(result)


class UpdateGroup(BaseMutation):
    """Mutación para actualizar un grupo/rol"""

    class Arguments:
        id = graphene.Int(required=True)
        name = graphene.String(required=True)

    group = graphene.Field(GroupType)

    @classmethod
    def mutate(cls, root, info, id, name):
        data = {"name": name}
        result = GroupService.update_group(id, data)
        return cls.build(result)


class DeleteGroup(BaseMutation):
    """Mutación para eliminar un grupo/rol"""

    class Arguments:
        id = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, id):
        result = GroupService.delete_group(id)
        return cls.build(result)


# ============================================
# MUTACIONES DE PERFILES
# ============================================


class CreateProfile(BaseMutation):
    """Mutación para crear un perfil"""

    class Arguments:
        input = ProfileInputType(required=True)

    profile = graphene.Field(ProfileType)

    @classmethod
    def mutate(cls, root, info, input):
        data = {
            "user_id": input.user_id,
            "ocupation": input.get("ocupation"),
        }
        result = ProfileService.create_profile(data)
        return cls.build(result)


class UpdateProfile(BaseMutation):
    """Mutación para actualizar un perfil"""

    class Arguments:
        user_id = graphene.Int(required=True)
        ocupation = graphene.String(required=False)

    profile = graphene.Field(ProfileType)

    @classmethod
    def mutate(cls, root, info, user_id, ocupation=None):
        data = {}
        if ocupation is not None:
            data["ocupation"] = ocupation
        result = ProfileService.update_profile(user_id, data)
        return cls.build(result)


class DeleteProfile(BaseMutation):
    """Mutación para eliminar un perfil"""

    class Arguments:
        user_id = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, user_id):
        result = ProfileService.delete_profile(user_id)
        return cls.build(result)


# ============================================
# MUTACIONES DE CATEGORÍAS DE PERMISOS
# ============================================


class CreatePermissionCategory(BaseMutation):
    """Mutación para crear una categoría de permisos"""

    class Arguments:
        input = PermissionCategoryInputType(required=True)

    category = graphene.Field(PermissionCategoryType)

    @classmethod
    def mutate(cls, root, info, input):
        data = {
            "name": input.name,
            "code": input.code,
            "parent_id": input.get("parent_id"),
            "is_active": input.get("is_active", True),
        }
        result = PermissionCategoryService.create_category(data)
        return cls.build(result)


class UpdatePermissionCategory(BaseMutation):
    """Mutación para actualizar una categoría de permisos"""

    class Arguments:
        id = graphene.Int(required=True)
        name = graphene.String(required=False)
        code = graphene.String(required=False)
        is_active = graphene.Boolean(required=False)

    category = graphene.Field(PermissionCategoryType)

    @classmethod
    def mutate(cls, root, info, id, **kwargs):
        data = {k: v for k, v in kwargs.items() if v is not None}
        result = PermissionCategoryService.update_category(id, data)
        return cls.build(result)


class DeletePermissionCategory(BaseMutation):
    """Mutación para eliminar una categoría de permisos"""

    class Arguments:
        id = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, id):
        result = PermissionCategoryService.delete_category(id)
        return cls.build(result)


# ============================================
# MUTACIONES DE ASIGNACIÓN DE PERMISOS
# ============================================


class AssignPermissionToCategory(BaseMutation):
    """Mutación para asignar un permiso a una categoría"""

    class Arguments:
        input = PermissionCategoryPermissionInputType(required=True)

    assignment = graphene.Field(PermissionCategoryPermissionType)

    @classmethod
    def mutate(cls, root, info, input):
        data = {
            "category_id": input.category_id,
            "permission_id": input.permission_id,
            "label": input.get("label", ""),
        }
        result = PermissionCategoryPermissionService.assign_permission(data)
        return cls.build(result)


class RemovePermissionFromCategory(BaseMutation):
    """Mutación para remover un permiso de una categoría"""

    class Arguments:
        assignment_id = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, assignment_id):
        result = PermissionCategoryPermissionService.remove_permission(assignment_id)
        return cls.build(result)


# ============================================
# AGRUPACIÓN DE MUTACIONES
# ============================================


class UserMutations(graphene.ObjectType):
    """Agrupa todas las mutaciones de usuarios"""

    create_user = CreateUser.Field()
    update_user = UpdateUser.Field()
    delete_user = DeleteUser.Field()


class GroupMutations(graphene.ObjectType):
    """Agrupa todas las mutaciones de grupos"""

    create_group = CreateGroup.Field()
    update_group = UpdateGroup.Field()
    delete_group = DeleteGroup.Field()


class ProfileMutations(graphene.ObjectType):
    """Agrupa todas las mutaciones de perfiles"""

    create_profile = CreateProfile.Field()
    update_profile = UpdateProfile.Field()
    delete_profile = DeleteProfile.Field()


class PermissionMutations(graphene.ObjectType):
    """Agrupa todas las mutaciones de permisos"""

    create_permission_category = CreatePermissionCategory.Field()
    update_permission_category = UpdatePermissionCategory.Field()
    delete_permission_category = DeletePermissionCategory.Field()
    assign_permission_to_category = AssignPermissionToCategory.Field()
    remove_permission_from_category = RemovePermissionFromCategory.Field()
