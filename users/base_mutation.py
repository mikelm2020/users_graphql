import graphene


# Inicio de sesión
# Necesario para generar el JWT y acceder a generateOTP
class BaseMutation(graphene.Mutation):
    """
    Clase base para todas las mutaciones GraphQL.
    Estandariza los campos comunes que se deberian devolver en todas las respuestas
    Probar si es valida para implementar globalmente.
    """

    success = graphene.Boolean()
    message = graphene.String()

    class Meta:
        abstract = True

    @classmethod
    def _success_response(cls, message="Success operation", **kwargs):
        """
        Retorna una respuesta de éxito con el mensaje y campos adicionales.
        """
        return cls(success=True, message=message, **kwargs)

    @classmethod
    def _error_response(cls, message="Operation failed", **kwargs):
        """
        Retorna una respuesta de error con el mensaje y campos adicionales.
        """
        return cls(success=False, message=message, **kwargs)

    @classmethod
    def build(cls, result: dict):
        """
        Convierte un dict del servicio en una respuesta GraphQL.

        El dict debe tener al menos:
            - success: bool
            - message: str
        """
        if not result:
            return cls._error_response(message="Empty response from service")

        if not result.get("success", False):
            return cls._error_response(result.get("message", "Unknown error"))

        data = {k: v for k, v in result.items() if k not in ["success", "message"]}
        print(data)
        return cls._success_response(**data)
