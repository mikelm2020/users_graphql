from typing import Optional

from django.contrib.auth import get_user_model
from django.db.models import Q

from abstracts.repositories import BaseRepositoryBuilder
from users.models import Provider

User = get_user_model()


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
