import pydantic


class Issuer(pydantic.BaseModel):
    """Base class for any entity that issues signed security credentials.
    For practical purposes this means an *OAuth 2.x issuer*, but some
    authorization servers also need to support other protocols (such as
    SAML 2.0).
    """
    __module__: str = 'oauthx.models'

    #: Specifies the allowed JOSE algorithms (see :rfc:`7518`) that this
    #: issuer allows for signature validation.
    allowed_jose_algorithms: list[str] = pydantic.Field(
        default_factory=lambda: []
    )

    #: The default time-to-live for a security credential, if not otherwise
    #: specified, in seconds. The default value is ``3600`` (1 hour).
    ttl: int = pydantic.Field(
        default=3600,
        ge=60
    )

    @property
    def issuer_id(self) -> str:
        return self.get_issuer_identifier()

    def get_issuer_identifier(self) -> str:
        raise NotImplementedError(
            f'{type(self).__name__}.get_issuer_identifier() is not implemented.'
        )