from collections.abc import Callable
from collections.abc import Awaitable
from typing import Any
from typing import Protocol
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from oauthx.bases import AbstractStorageBackend


class IOAuthContainer(Protocol):

    @property
    def storage(
        self,
    ) -> Callable[..., AbstractStorageBackend | Awaitable[AbstractStorageBackend]]: ...

    def check_dependencies(self) -> Any: ...
    def init_resources(self) -> Any: ...
    def shutdown_resources(self) -> Any: ...
    def wire(self, *args: Any, **kwargs: Any) -> Any: ...