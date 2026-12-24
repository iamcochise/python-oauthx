import enum


class PKCEChallengeMethod(enum.StrEnum):
    """A :class:`enum.StrEnum` implementation holding the PKCE challenge
    methods as specified in [`IANA-OAUTH`_].
    """
    __module__: str = 'oauthx.types'

    PLAIN = 'plain'
    S256  = 'S256'