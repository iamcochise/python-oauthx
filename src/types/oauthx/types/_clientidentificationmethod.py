import enum


class ClientIdentificationMethod(enum.StrEnum):
    """A :class:`enum.StrEnum` implementation holding the client identification
    methods.
    """
    __module__: str = 'oauthx.types'

    NONE        = 'none'
    BASIC       = 'basic'
    PARAMS      = 'params'
    ASSERTION   = 'assertion'