import enum


class Encoding(str, enum.Enum):
    """Specifies an encoding format for interactions with the authorization
    server.
    """
    __module__: str = 'oauthx.types'

    #: Indicates that a request body is encoded as ``application/json``.
    JSON = 'json'

    #: Indicates that a request is encoded as ``application/x-www-form-urlencoded``.
    FORM = 'form'