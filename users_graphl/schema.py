import graphene

from users.graphql.mutations import UserMutations

from .queries import UserQueries


class Query(UserQueries, graphene.ObjectType):
    pass


class Mutation(UserMutations, graphene.ObjectType):
    pass


schema = graphene.Schema(query=Query, mutation=Mutation)
