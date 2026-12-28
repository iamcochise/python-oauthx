from ._abstractclient import AbstractClient


class NullClient(AbstractClient):
    """A :class:`AbstractClient` implementation that represents
    a non-existant client.
    """
    __module__: str = 'oauthx.models'

    def is_confidential(self) -> bool:
        return False