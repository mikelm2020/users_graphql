# repositories.py
from typing import List, Optional

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db.models import Q

from abstracts.repositories import BaseRepositoryBuilder

from .models import Mayorista, Profile, Provider, UserAssociation

User = get_user_model()


class UserRepository(BaseRepositoryBuilder[User]):
    """Repositorio para operaciones de usuarios"""

    __model__ = User

    @classmethod
    def get_by_username(cls, username: str) -> Optional[User]:
        """Obtiene un usuario por username"""
        return cls.find_records(username=username, first=True)

    @classmethod
    def get_by_email(cls, email: str) -> Optional[User]:
        """Obtiene un usuario por email"""
        return cls.find_records(email=email, first=True)

    @classmethod
    def exists_by_username(cls, username: str) -> bool:
        """Verifica si existe un usuario con el username dado"""
        return cls.__model__.objects.filter(username=username).exists()

    @classmethod
    def exists_by_email(cls, email: str) -> bool:
        """Verifica si existe un usuario con el email dado"""
        return cls.__model__.objects.filter(email=email).exists()

    @classmethod
    def get_all_active(cls, as_queryset: bool = False):
        """Obtiene todos los usuarios activos"""
        return cls.find_records(is_active=True, as_queryset=as_queryset)

    @classmethod
    def get_by_role(cls, role_name: str, as_queryset: bool = False):
        """Obtiene usuarios por nombre de rol"""
        return cls.find_records(role_id__name=role_name, as_queryset=as_queryset)

    @classmethod
    def create(
        cls,
        username: str,
        email: str,
        password: str,
        name: str,
        paternal_sure_name: str,
        maternal_sure_name: str,
        role: Optional[Group] = None,
        is_active: bool = True,
    ) -> User:
        """Crea un nuevo usuario"""
        user = cls.__model__.objects.create_user(
            username=username,
            email=email,
            password=password,
            name=name,
            paternal_sure_name=paternal_sure_name,
            maternal_sure_name=maternal_sure_name,
            role_id=role,
            is_active=is_active,
        )
        return user

    @classmethod
    def update(cls, user: User, **kwargs) -> User:
        """Actualiza un usuario"""
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        return cls.save_record(user)

    @classmethod
    def soft_delete(cls, user: User) -> User:
        """Desactiva un usuario (soft delete)"""
        user.is_active = False
        return cls.save_record(user)

    @classmethod
    def search(cls, query: str, as_queryset: bool = False):
        """Busca usuarios por nombre, username o email"""
        q_object = (
            Q(username__icontains=query)
            | Q(email__icontains=query)
            | Q(name__icontains=query)
            | Q(paternal_sure_name__icontains=query)
            | Q(maternal_sure_name__icontains=query)
        )
        return cls.find_records(q_object=q_object, as_queryset=as_queryset)


class ProfileRepository(BaseRepositoryBuilder[Profile]):
    """Repositorio para operaciones de perfiles"""

    __model__ = Profile
    __pk_field__ = "user_id"

    @classmethod
    def get_by_user_id(cls, user_id: int) -> Optional[Profile]:
        """Obtiene un perfil por ID de usuario"""
        return cls.get_by_id(user_id)

    @classmethod
    def create(cls, user: User, ocupation: str = None) -> Profile:
        """Crea un nuevo perfil"""
        profile = cls.__model__(user_id=user, ocupation=ocupation)
        return cls.save_record(profile)

    @classmethod
    def update(cls, profile: Profile, ocupation: str) -> Profile:
        """Actualiza un perfil"""
        profile.ocupation = ocupation
        return cls.save_record(profile)

    @classmethod
    def get_or_create(cls, user: User, ocupation: str = None) -> tuple[Profile, bool]:
        """Obtiene o crea un perfil"""
        return cls.__model__.objects.get_or_create(
            user_id=user, defaults={"ocupation": ocupation}
        )


class RoleRepository(BaseRepositoryBuilder[Group]):
    """Repositorio para operaciones de roles (Groups)"""

    __model__ = Group

    @classmethod
    def get_by_name(cls, name: str) -> Optional[Group]:
        """Obtiene un rol por nombre"""
        return cls.find_records(name=name, first=True)

    @classmethod
    def exists_by_name(cls, name: str) -> bool:
        """Verifica si existe un rol con el nombre dado"""
        return cls.__model__.objects.filter(name=name).exists()

    @classmethod
    def get_or_create(cls, name: str) -> tuple[Group, bool]:
        """Obtiene o crea un rol"""
        return cls.__model__.objects.get_or_create(name=name)

    @classmethod
    def get_all_except(cls, excluded_names: List[str], as_queryset: bool = False):
        """Obtiene todos los roles excepto los especificados"""
        queryset = cls.__model__.objects.exclude(name__in=excluded_names)
        return queryset if as_queryset else list(queryset)


class ProviderRepository(BaseRepositoryBuilder[Provider]):
    """Repositorio para operaciones de proveedores"""

    __model__ = Provider

    @classmethod
    def get_by_rfc(cls, rfc: str) -> Optional[Provider]:
        """Obtiene un proveedor por RFC"""
        return cls.find_records(rfc=rfc, first=True)

    @classmethod
    def exists_by_rfc(cls, rfc: str) -> bool:
        """Verifica si existe un proveedor con el RFC dado"""
        return cls.__model__.objects.filter(rfc=rfc).exists()

    @classmethod
    def exists_by_company_name(cls, company_name: str) -> bool:
        """Verifica si existe un proveedor con la razón social dada"""
        return cls.__model__.objects.filter(company_name=company_name).exists()

    @classmethod
    def exists_by_company_email(cls, company_email: str) -> bool:
        """Verifica si existe un proveedor con el email dado"""
        return cls.__model__.objects.filter(company_email=company_email).exists()

    @classmethod
    def get_all_active(cls, as_queryset: bool = False):
        """Obtiene todos los proveedores activos"""
        return cls.find_records(status="activo", as_queryset=as_queryset)

    @classmethod
    def get_by_status(cls, status: str, as_queryset: bool = False):
        """Obtiene proveedores por status"""
        return cls.find_records(status=status, as_queryset=as_queryset)

    @classmethod
    def get_by_kam(cls, kam_id: int, as_queryset: bool = False):
        """Obtiene proveedores por KAM"""
        return cls.find_records(kam_id=kam_id, as_queryset=as_queryset)

    @classmethod
    def create(
        cls,
        name: str,
        rfc: str,
        company_name: str,
        company_email: str,
        status: str = "activo",
        kam: Optional[User] = None,
    ) -> Provider:
        """Crea un nuevo proveedor"""
        provider = cls.__model__(
            name=name,
            rfc=rfc,
            company_name=company_name,
            company_email=company_email,
            status=status,
            kam=kam,
        )
        return cls.save_record(provider)

    @classmethod
    def update(cls, provider: Provider, **kwargs) -> Provider:
        """Actualiza un proveedor"""
        for key, value in kwargs.items():
            if hasattr(provider, key):
                setattr(provider, key, value)
        return cls.save_record(provider)

    @classmethod
    def search(cls, query: str, as_queryset: bool = False):
        """Busca proveedores por nombre, RFC o razón social"""
        q_object = (
            Q(name__icontains=query)
            | Q(rfc__icontains=query)
            | Q(company_name__icontains=query)
            | Q(company_email__icontains=query)
        )
        return cls.find_records(q_object=q_object, as_queryset=as_queryset)


class MayoristaRepository(BaseRepositoryBuilder[Mayorista]):
    """Repositorio para operaciones de mayoristas"""

    __model__ = Mayorista

    @classmethod
    def get_by_name(cls, name: str) -> Optional[Mayorista]:
        """Obtiene un mayorista por nombre"""
        return cls.find_records(name=name, first=True)

    @classmethod
    def create(cls, name: str) -> Mayorista:
        """Crea un nuevo mayorista"""
        mayorista = cls.__model__(name=name)
        return cls.save_record(mayorista)

    @classmethod
    def update(cls, mayorista: Mayorista, name: str) -> Mayorista:
        """Actualiza un mayorista"""
        mayorista.name = name
        return cls.save_record(mayorista)

    @classmethod
    def search(cls, query: str, as_queryset: bool = False):
        """Busca mayoristas por nombre"""
        return cls.find_records(name__icontains=query, as_queryset=as_queryset)


class UserAssociationRepository(BaseRepositoryBuilder[UserAssociation]):
    """Repositorio para operaciones de asociaciones de usuarios"""

    __model__ = UserAssociation

    @classmethod
    def get_by_user(cls, user_id: int, as_queryset: bool = False):
        """Obtiene todas las asociaciones de un usuario"""
        return cls.find_records(user_id=user_id, as_queryset=as_queryset)

    @classmethod
    def get_by_provider(cls, provider_id: int, as_queryset: bool = False):
        """Obtiene todas las asociaciones de un proveedor"""
        return cls.find_records(provider_id=provider_id, as_queryset=as_queryset)

    @classmethod
    def get_by_mayorista(cls, mayorista_id: int, as_queryset: bool = False):
        """Obtiene todas las asociaciones de un mayorista"""
        return cls.find_records(mayorista_id=mayorista_id, as_queryset=as_queryset)

    @classmethod
    def get_users_by_provider(cls, provider_id: int, as_queryset: bool = False):
        """Obtiene todos los usuarios de un proveedor"""
        queryset = User.objects.filter(
            userassociation__provider_id=provider_id
        ).distinct()
        return queryset if as_queryset else list(queryset)

    @classmethod
    def get_users_by_mayorista(cls, mayorista_id: int, as_queryset: bool = False):
        """Obtiene todos los usuarios de un mayorista"""
        queryset = User.objects.filter(
            userassociation__mayorista_id=mayorista_id
        ).distinct()
        return queryset if as_queryset else list(queryset)

    @classmethod
    def create_provider_association(
        cls, user: User, provider: Provider
    ) -> UserAssociation:
        """Crea una asociación usuario-proveedor"""
        association = cls.__model__(
            user_id=user, provider_id=provider, mayorista_id=None
        )
        return cls.save_record(association)

    @classmethod
    def create_mayorista_association(
        cls, user: User, mayorista: Mayorista
    ) -> UserAssociation:
        """Crea una asociación usuario-mayorista"""
        association = cls.__model__(
            user_id=user, provider_id=None, mayorista_id=mayorista
        )
        return cls.save_record(association)

    @classmethod
    def exists_provider_association(cls, user_id: int, provider_id: int) -> bool:
        """Verifica si existe una asociación usuario-proveedor"""
        return cls.__model__.objects.filter(
            user_id=user_id, provider_id=provider_id
        ).exists()

    @classmethod
    def exists_mayorista_association(cls, user_id: int, mayorista_id: int) -> bool:
        """Verifica si existe una asociación usuario-mayorista"""
        return cls.__model__.objects.filter(
            user_id=user_id, mayorista_id=mayorista_id
        ).exists()

    @classmethod
    def delete_by_user(cls, user_id: int) -> None:
        """Elimina todas las asociaciones de un usuario"""
        cls.__model__.objects.filter(user_id=user_id).delete()
