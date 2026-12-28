from collections.abc import Awaitable
from typing import Literal
from typing import overload

from oauthx.models import AbstractClient
from oauthx.models import Realm
from ._utils import implement


class AbstractStorageBackend:
    """The base class for all :mod:`oauthx` storage backend
    implementations.
    """
    DoesNotExist = type('DoesNotExist', (Exception,), {})

    # Public methods - must be overriden by implementations.
    @implement
    async def client_async(self, client_id: str) -> AbstractClient | None:
        ...

    @implement
    def client_sync(self, client_id: str) -> AbstractClient | None:
        ...

    @implement
    async def realm_async(self, hostname: str) -> Realm | None:
        ...

    @implement
    def realm_sync(self, hostname: str) -> Realm | None:
        ...

    # Interface
    @overload
    def client(self, client_id: str) -> Awaitable[AbstractClient | None]: ...

    @overload
    def client(self, client_id: str, *, sync: Literal[False]) -> Awaitable[AbstractClient | None]: ...

    @overload
    def client(self, client_id: str, *, sync: Literal[True]) -> AbstractClient | None: ...

    def client(
        self,
        client_id: str,
        *,
        sync: bool = False,
    ) -> AbstractClient | None | Awaitable[AbstractClient | None]:
        return (
            self._client_sync(client_id)
            if sync else
            self._client_async(client_id)
        )

    async def _client_async(self, client_id: str):
        return await self.client_async(client_id)

    def _client_sync(self, client_id: str):
        return self.client_sync(client_id)

    @overload
    def realm(self, hostname: str) -> Awaitable[Realm | None]: ...

    @overload
    def realm(self, hostname: str, *, sync: Literal[False]) -> Awaitable[Realm | None]: ...

    @overload
    def realm(self, hostname: str, *, sync: Literal[True]) -> Realm | None: ...

    def realm(
        self,
        hostname: str,
        *,
        sync: bool = False,
    ) -> Realm | None | Awaitable[Realm | None]:
        return (
            self._realm_sync(hostname)
            if sync else
            self._realm_async(hostname)
        )

    async def _realm_async(self, hostname: str):
        return await self.realm_async(hostname)

    def _realm_sync(self, hostname: str):
        return self.realm_sync(hostname)