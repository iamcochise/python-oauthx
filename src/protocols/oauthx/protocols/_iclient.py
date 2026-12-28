from typing import Protocol


class IClient(Protocol):
    __module__: str = 'oauthx.protocols'

    def is_authenticated(self) -> bool: ...