"""Schema principal de GraphQL"""

import graphene

from .mutations import (
    GroupMutations,
    PermissionMutations,
    ProfileMutations,
    UserMutations,
)
from .queries import Query


class Mutation(
    UserMutations,
    GroupMutations,
    ProfileMutations,
    PermissionMutations,
    graphene.ObjectType,
):
    """Agrupa todas las mutaciones del proyecto"""

    pass


schema = graphene.Schema(query=Query, mutation=Mutation)
