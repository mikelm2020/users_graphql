from django.contrib.auth import get_user_model

from abstracts.repositories import BaseRepositoryBuilder
from users.models import Mayorista, Provider, UserAssociation

User = get_user_model()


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
