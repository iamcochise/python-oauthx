import enum


class GrantTypeEnum(enum.StrEnum):
    """A :class:`enum.StrEnum` implementation holding the grant types
    as specified in [`IANA-OAUTH`_].
    """
    __module__: str = 'oauthx.types'

    DEVICE_CODE         = 'urn:ietf:params:oauth:grant-type:device_code'
    JWT_BEARER          = 'urn:ietf:params:oauth:grant-type:jwt-bearer'
    SAML2_BEARER        = 'urn:ietf:params:oauth:grant-type:saml2-bearer'
    TOKEN_EXCHANGE      = 'urn:ietf:params:oauth:grant-type:token-exchange'
    AUTHORIZATION_CODE  = 'authorization_code'
    REFRESH_TOKEN       = 'refresh_token'
    IMPLICIT            = 'implicit'
    PASSWORD            = 'password'
    CLIENT_CREDENTIALS  = 'client_credentials'
    CIBA                = 'urn:openid:params:grant-type:ciba'
    UMA_TICKET          = 'urn:ietf:params:oauth:grant-type:uma-ticket'
    PRE_AUTHORIZED_CODE = 'urn:ietf:params:oauth:grant-type:pre-authorized_code'

    def is_proprietary(self):
        return False