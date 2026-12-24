import enum


class ClientAuthenticationMethod(enum.StrEnum):
    """A :class:`enum.StrEnum` implementation holding the client authentication
    methods as specified in [`IANA-OAUTH`_].
    """
    __module__: str = 'oauthx.types'

    NONE                        = 'none'
    CLIENT_SECRET_POST          = 'client_secret_post'
    CLIENT_SECRET_BASIC         = 'client_secret_basic'
    CLIENT_SECRET_JWT           = 'client_secret_jwt'
    PRIVATE_KEY_JWT             = 'private_key_jwt'
    TLS_CLIENT_AUTH             = 'tls_client_auth'
    SELF_SIGNED_TLS_CLIENT_AUTH = 'self_signed_tls_client_auth'
    ATTESTED_JWT_CLIENT_AUTH    = 'attest_jwt_client_auth'