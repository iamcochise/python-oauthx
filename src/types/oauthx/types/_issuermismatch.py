from ._protocolerror import ProtocolError


class IssuerMismatch(ProtocolError):
    """Raised when an :rfc:`9207` issuer identifier does not match
    the expected value.
    """
    __module__: str = 'oauthx.types'

    def __init__(self, msg: str, expected: str, actual: str):
        self.actual = actual
        self.expected = expected
        self.message = msg