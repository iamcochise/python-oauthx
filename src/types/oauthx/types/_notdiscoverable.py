from typing import Sequence


class NotDiscoverable(Exception):
    """Raised when the authorization servers' metadata can not be
    discovered using its well-known endpoints.
    """
    __module__: str = 'oauthx.types'

    def __init__(self, tried: Sequence[str]) -> None:
        self.tried = tried