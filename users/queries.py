"""Queries de GraphQL para usuarios, perfiles, grupos y permisos"""

import graphene
from django.contrib.auth.models import Group, Permission

from .models import PermissionCategory, PermissionCategoryPermission, Profile, User
from .types import (
    GroupType,
    PermissionCategoryPermissionType,
    PermissionCategoryType,
    PermissionType,
    ProfileType,
    UserType,
)


class Query(graphene.ObjectType):
    """Query principal con todos los queries del modulo de usuarios"""

    # ============================================
    # QUERIES DE USUARIOS
    # ============================================
    all_users = graphene.List(UserType)
    user_by_id = graphene.Field(UserType, id=graphene.Int(required=True))
    user_by_username = graphene.Field(UserType, username=graphene.String(required=True))
    user_by_email = graphene.Field(UserType, email=graphene.String(required=True))

    def resolve_all_users(self, info):
        """Obtiene todos los usuarios"""
        return User.objects.select_related("role_id").all()

    def resolve_user_by_id(self, info, id):
        """Obtiene un usuario por ID"""
        try:
            return User.objects.select_related("role_id").get(id=id)
        except User.DoesNotExist:
            return None

    def resolve_user_by_username(self, info, username):
        """Obtiene un usuario por username"""
        try:
            return User.objects.select_related("role_id").get(username=username)
        except User.DoesNotExist:
            return None

    def resolve_user_by_email(self, info, email):
        """Obtiene un usuario por email"""
        try:
            return User.objects.select_related("role_id").get(email=email)
        except User.DoesNotExist:
            return None

    # ============================================
    # QUERIES DE GRUPOS/ROLES
    # ============================================
    all_groups = graphene.List(GroupType)
    group_by_id = graphene.Field(GroupType, id=graphene.Int(required=True))
    group_by_name = graphene.Field(GroupType, name=graphene.String(required=True))

    def resolve_all_groups(self, info):
        """Obtiene todos los grupos/roles"""
        return Group.objects.prefetch_related("permissions").all()

    def resolve_group_by_id(self, info, id):
        """Obtiene un grupo por ID"""
        try:
            return Group.objects.prefetch_related("permissions").get(id=id)
        except Group.DoesNotExist:
            return None

    def resolve_group_by_name(self, info, name):
        """Obtiene un grupo por nombre"""
        try:
            return Group.objects.prefetch_related("permissions").get(name=name)
        except Group.DoesNotExist:
            return None

    # ============================================
    # QUERIES DE PERFILES
    # ============================================
    all_profiles = graphene.List(ProfileType)
    profile_by_user_id = graphene.Field(ProfileType, user_id=graphene.Int(required=True))

    def resolve_all_profiles(self, info):
        """Obtiene todos los perfiles"""
        return Profile.objects.select_related("user_id").all()

    def resolve_profile_by_user_id(self, info, user_id):
        """Obtiene un perfil por user_id"""
        try:
            return Profile.objects.select_related("user_id").get(user_id=user_id)
        except Profile.DoesNotExist:
            return None

    # ============================================
    # QUERIES DE PERMISOS
    # ============================================
    all_permissions = graphene.List(PermissionType)
    permission_by_id = graphene.Field(PermissionType, id=graphene.Int(required=True))

    def resolve_all_permissions(self, info):
        """Obtiene todos los permisos"""
        return Permission.objects.select_related("content_type").all()

    def resolve_permission_by_id(self, info, id):
        """Obtiene un permiso por ID"""
        try:
            return Permission.objects.select_related("content_type").get(id=id)
        except Permission.DoesNotExist:
            return None

    # ============================================
    # QUERIES DE CATEGORIAS DE PERMISOS
    # ============================================
    all_permission_categories = graphene.List(PermissionCategoryType)
    permission_category_by_id = graphene.Field(
        PermissionCategoryType, id=graphene.Int(required=True)
    )
    permission_category_by_code = graphene.Field(
        PermissionCategoryType, code=graphene.String(required=True)
    )
    root_permission_categories = graphene.List(PermissionCategoryType)

    def resolve_all_permission_categories(self, info):
        """Obtiene todas las categorias de permisos"""
        return PermissionCategory.objects.all()

    def resolve_permission_category_by_id(self, info, id):
        """Obtiene una categoria por ID"""
        try:
            return PermissionCategory.objects.get(id=id)
        except PermissionCategory.DoesNotExist:
            return None

    def resolve_permission_category_by_code(self, info, code):
        """Obtiene una categoria por codigo"""
        try:
            return PermissionCategory.objects.get(code=code)
        except PermissionCategory.DoesNotExist:
            return None

    def resolve_root_permission_categories(self, info):
        """Obtiene solo las categorias raiz (sin parent)"""
        return PermissionCategory.objects.filter(parent__isnull=True)

    # ============================================
    # QUERIES DE ASIGNACIONES DE PERMISOS
    # ============================================
    all_permission_assignments = graphene.List(PermissionCategoryPermissionType)
    permission_assignments_by_category = graphene.List(
        PermissionCategoryPermissionType, category_id=graphene.Int(required=True)
    )

    def resolve_all_permission_assignments(self, info):
        """Obtiene todas las asignaciones de permisos a categorias"""
        return PermissionCategoryPermission.objects.select_related(
            "category", "permission"
        ).all()

    def resolve_permission_assignments_by_category(self, info, category_id):
        """Obtiene las asignaciones de una categoria especifica"""
        return PermissionCategoryPermission.objects.select_related(
            "category", "permission"
        ).filter(category_id=category_id)
