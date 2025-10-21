from typing import Optional

from django.contrib.auth import get_user_model

from abstracts.repositories import BaseRepositoryBuilder
from users.models import Mayorista

User = get_user_model()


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
