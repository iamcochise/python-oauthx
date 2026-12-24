import enum


class TokenTypeEnum(enum.StrEnum):
    """A :class:`enum.StrEnum` implementation holding the token types
    as specified in [`IANA-OAUTH`_].
    """
    __module__: str = 'oauthx.types'

    ACCESS_TOKEN    = 'urn:ietf:params:oauth:token-type:access_token'
    REFRESH_TOKEN   = 'urn:ietf:params:oauth:token-type:refresh_token'
    ID_TOKEN        = 'urn:ietf:params:oauth:token-type:id_token'
    SAML1           = 'urn:ietf:params:oauth:token-type:saml1'
    SAML2           = 'urn:ietf:params:oauth:token-type:saml2'
    JWT             = 'urn:ietf:params:oauth:token-type:jwt'

    def is_proprietary(self):
        return False