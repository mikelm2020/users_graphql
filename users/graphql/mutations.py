# mutations.py
import graphene
from abstracts.mutations import BaseMutation
from graphene_django import DjangoObjectType

from .models import Mayorista, Provider, User
from .services import MayoristaUserCreationService, ProviderUserCreationService


class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = "__all__"


class ProviderType(DjangoObjectType):
    class Meta:
        model = Provider
        fields = "__all__"


class MayoristaType(DjangoObjectType):
    class Meta:
        model = Mayorista
        fields = "__all__"


class ProviderStatusEnum(graphene.Enum):
    ACTIVE = "activo"
    SUSPEND = "suspendido"


class ProviderInput(graphene.InputObjectType):
    name = graphene.String(required=True)
    rfc = graphene.String(required=True)
    company_name = graphene.String(required=True)
    company_email = graphene.String(required=True)
    kam_id = graphene.ID(required=False)
    status = ProviderStatusEnum(required=False)


class UserInput(graphene.InputObjectType):
    username = graphene.String(required=True)
    email = graphene.String(required=True)
    name = graphene.String(required=True)
    paternal_sure_name = graphene.String(required=True)
    maternal_sure_name = graphene.String(required=True)
    password = graphene.String(required=True)
    ocupation = graphene.String(required=False)


class CreateUser(BaseMutation):
    """
    Mutación para crear usuarios según el tipo
    Usa el método build() de BaseMutation
    """

    class Arguments:
        user_type = graphene.String(required=True)
        user_data = UserInput(required=True)

        # Para tipo "proveedor"
        provider_option = graphene.String(required=False)
        provider_id = graphene.ID(required=False)
        provider_data = ProviderInput(required=False)

        # Para tipo "admin_mayorista"
        role_id = graphene.ID(required=False)
        mayorista_id = graphene.ID(required=False)

    # Campos adicionales específicos de esta mutación
    user = graphene.Field(UserType)
    provider = graphene.Field(ProviderType)
    mayorista = graphene.Field(MayoristaType)

    @classmethod
    def mutate(cls, root, info, user_type, user_data, **kwargs):
        """
        Punto de entrada de la mutación
        Delega toda la lógica a los servicios
        Los servicios retornan dict con success, message y datos
        """
        # Validar tipo de usuario
        if user_type not in ["proveedor", "admin_mayorista"]:
            return cls.build(
                {
                    "success": False,
                    "message": "Tipo de usuario inválido. Debe ser 'proveedor' o 'admin_mayorista'",
                    "user": None,
                    "provider": None,
                    "mayorista": None,
                }
            )

        # Convertir GraphQL input a diccionario
        user_data_dict = {
            "username": user_data.username,
            "email": user_data.email,
            "name": user_data.name,
            "paternal_sure_name": user_data.paternal_sure_name,
            "maternal_sure_name": user_data.maternal_sure_name,
            "password": user_data.password,
            "ocupation": user_data.ocupation,
        }

        # ========== CASO 1: PROVEEDOR ==========
        if user_type == "proveedor":
            provider_option = kwargs.get("provider_option")

            if not provider_option or provider_option not in ["nuevo", "existente"]:
                return cls.build(
                    {
                        "success": False,
                        "message": "Debe especificar si es un proveedor 'nuevo' o 'existente'",
                        "user": None,
                        "provider": None,
                        "mayorista": None,
                    }
                )

            # --- CASO 1A: Proveedor EXISTENTE ---
            if provider_option == "existente":
                provider_id = kwargs.get("provider_id")

                if not provider_id:
                    return cls.build(
                        {
                            "success": False,
                            "message": "Debe proporcionar el ID del proveedor existente",
                            "user": None,
                            "provider": None,
                            "mayorista": None,
                        }
                    )

                # Delegar al servicio que retorna dict
                result = ProviderUserCreationService.create_user_with_existing_provider(
                    provider_id=provider_id, user_data=user_data_dict
                )
                return cls.build(result)

            # --- CASO 1B: Proveedor NUEVO ---
            elif provider_option == "nuevo":
                provider_data_input = kwargs.get("provider_data")

                if not provider_data_input:
                    return cls.build(
                        {
                            "success": False,
                            "message": "Debe proporcionar los datos del nuevo proveedor",
                            "user": None,
                            "provider": None,
                            "mayorista": None,
                        }
                    )

                # Convertir GraphQL input a diccionario
                provider_data_dict = {
                    "name": provider_data_input.name,
                    "rfc": provider_data_input.rfc,
                    "company_name": provider_data_input.company_name,
                    "company_email": provider_data_input.company_email,
                    "kam_id": provider_data_input.kam_id,
                    "status": provider_data_input.status
                    if provider_data_input.status
                    else "activo",
                }

                # Delegar al servicio que retorna dict
                result = ProviderUserCreationService.create_user_with_new_provider(
                    provider_data=provider_data_dict, user_data=user_data_dict
                )
                return cls.build(result)

        # ========== CASO 2: ADMIN MAYORISTA ==========
        elif user_type == "admin_mayorista":
            role_id = kwargs.get("role_id")

            if not role_id:
                return cls.build(
                    {
                        "success": False,
                        "message": "Debe proporcionar el ID del rol Admin Mayorista",
                        "user": None,
                        "provider": None,
                        "mayorista": None,
                    }
                )

            mayorista_id = kwargs.get("mayorista_id")

            # Delegar al servicio que retorna dict
            result = MayoristaUserCreationService.create_admin_mayorista_user(
                role_id=role_id, user_data=user_data_dict, mayorista_id=mayorista_id
            )
            return cls.build(result)


class UserMutations(graphene.ObjectType):
    create_user = CreateUser.Field()
