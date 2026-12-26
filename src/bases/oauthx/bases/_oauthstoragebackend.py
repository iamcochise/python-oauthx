from collections.abc import Awaitable
from typing import Literal
from typing import overload

from oauthx.protocols import ITenant
from ._utils import implement


class OAuthStorageBackend:
    """The base class for all :mod:`oauthx` storage backend
    implementations.
    """

    @overload
    def tenant(self, hostname: str) -> Awaitable[ITenant]: ...

    @overload
    def tenant(self, hostname: str, *, sync: Literal[False]) -> Awaitable[ITenant]: ...

    @overload
    def tenant(self, hostname: str, *, sync: Literal[True]) -> ITenant: ...

    def tenant(
        self,
        hostname: str,
        *,
        sync: bool = False,
    ) -> ITenant | Awaitable[ITenant]:
        return (
            self._tenant_sync(hostname)
            if sync else
            self._tenant_async(hostname)
        )

    async def _tenant_async(self, hostname: str) -> ITenant:
        return await self.tenant_async(hostname)

    def _tenant_sync(self, hostname: str) -> ITenant:
        return self.tenant_sync(hostname)

    # Public methods - must be overriden by implementations.
    @implement
    async def tenant_async(self, hostname: str) -> ITenant:
        ...

    @implement
    def tenant_sync(self, hostname: str) -> ITenant:
        ...