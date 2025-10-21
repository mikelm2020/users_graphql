"""Tipos de GraphQL para usuarios, perfiles, grupos y permisos"""

import graphene
from django.contrib.auth.models import Group, Permission
from graphene_django import DjangoObjectType

from .models import (
    Mayorista,
    PermissionCategory,
    PermissionCategoryPermission,
    Profile,
    Provider,
    User,
    Warehouse,
)

# ============================================
# TIPOS DE MODELOS
# ============================================


class PermissionType(DjangoObjectType):
    class Meta:
        model = Permission
        fields = ("id", "name", "content_type", "codename")


class GroupType(DjangoObjectType):
    permissions_list = graphene.List(PermissionType)

    class Meta:
        model = Group
        fields = ("id", "name", "permissions")

    def resolve_permissions_list(self, info):
        return self.permissions.all()


class ProfileType(DjangoObjectType):
    class Meta:
        model = Profile
        fields = ("user_id", "ocupation")


class UserType(DjangoObjectType):
    role_name = graphene.String()
    profile = graphene.Field(ProfileType)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "role_id",
            "name",
            "paternal_sure_name",
            "maternal_sure_name",
            "is_active",
            "created_at",
        )

    def resolve_role_name(self, info):
        return self.role_id.name if self.role_id else None

    def resolve_profile(self, info):
        try:
            return self.user_profile
        except Profile.DoesNotExist:
            return None


class PermissionCategoryPermissionType(DjangoObjectType):
    class Meta:
        model = PermissionCategoryPermission
        fields = ("id", "category", "permission", "label")


class PermissionCategoryType(DjangoObjectType):
    children = graphene.List(lambda: PermissionCategoryType)
    permissions = graphene.List(PermissionCategoryPermissionType)
    depth = graphene.Int()

    class Meta:
        model = PermissionCategory
        fields = ("id", "name", "code", "is_active", "parent")

    def resolve_children(self, info):
        return self.get_children()

    def resolve_permissions(self, info):
        return self.category_permissions.all()

    def resolve_depth(self, info):
        return self.get_depth()


class ProviderType(DjangoObjectType):
    class Meta:
        model = Provider
        fields = "__all__"


class WarehouseType(DjangoObjectType):
    class Meta:
        model = Warehouse
        fields = "__all__"


class MayoristaType(DjangoObjectType):
    class Meta:
        model = Mayorista
        fields = "__all__"


# ============================================
# ENUM TYPES
# ============================================
class TypeofUserEnum(graphene.Enum):
    TYPE_MAYORISTA = "mayorista"
    TYPE_PROVIDER = "provider"


class ProviderOptionEnum(graphene.Enum):
    OPTION_NEW = "nuevo"
    OPTION_EXISTS = "existente"


# ============================================
# INPUT TYPES
# ============================================


class UserInputType(graphene.InputObjectType):
    username = graphene.String(required=True)
    email = graphene.String(required=True)
    password = graphene.String(required=True)
    name = graphene.String(required=True)
    paternal_sure_name = graphene.String(required=True)
    maternal_sure_name = graphene.String(required=True)
    role_id = graphene.Int(required=False)
    is_active = graphene.Boolean(required=False, default_value=True)


class ProfileInputType(graphene.InputObjectType):
    user_id = graphene.Int(required=True)
    ocupation = graphene.String(required=False)


class GroupInputType(graphene.InputObjectType):
    name = graphene.String(required=True)


class PermissionCategoryInputType(graphene.InputObjectType):
    name = graphene.String(required=True)
    code = graphene.String(required=True)
    parent_id = graphene.Int(required=False)
    is_active = graphene.Boolean(required=False, default_value=True)


class PermissionCategoryPermissionInputType(graphene.InputObjectType):
    category_id = graphene.Int(required=True)
    permission_id = graphene.Int(required=True)
    label = graphene.String(required=False)


class ProviderInputType(graphene.InputObjectType):
    name = graphene.String(required=True)
    kam = graphene.Int(required=False)
    rfc = graphene.String(required=True)
    company_name = graphene.String(required=True)
    company_email = graphene.String(required=True)


class WarehouseInputType(graphene.InputObjectType):
    kam = graphene.Int(required=False)
    name = graphene.String(required=True)
    addres_line1 = graphene.String(required=True)
    addres_line2 = graphene.String(required=True)
    city = graphene.String(required=True)
    state = graphene.String(required=True)
    zip_code = graphene.String(required=True)
    country = graphene.String(required=True)
    latitude = graphene.Decimal(required=False)
    longitude = graphene.Decimal(required=False)
