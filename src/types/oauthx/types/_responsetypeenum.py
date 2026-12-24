import enum


class ResponseTypeEnum(enum.StrEnum):
    """A :class:`enum.StrEnum` implementation holding the response types
    as specified in [`IANA-OAUTH`_].
    """
    __module__: str = 'oauthx.types'

    CODE                = 'code'
    CODE_ID_TOKEN       = 'code id_token'
    CODE_ID_TOKEN_TOKEN = 'code id_token token'
    CODE_TOKEN          = 'code token'
    ID_TOKEN            = 'id_token'
    ID_TOKEN_TOKEN      = 'id_token token'
    NONE                = 'none'
    TOKEN               = 'token'
    VP_TOKEN            = 'vp_token'
    VP_TOKEN_ID_TOKEN   = 'vp_token id_token'

    def is_proprietary(self):
        return False