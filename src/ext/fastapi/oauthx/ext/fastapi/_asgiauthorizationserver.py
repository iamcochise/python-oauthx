import functools
import inspect
import sys
from collections.abc import Callable
from typing import Any
from typing import Awaitable

import fastapi
import pydantic
from aegisx.ext import ioc
from dependency_injector.containers import Container
from dependency_injector.providers import Provider
from dependency_injector.wiring import inject
from dependency_injector.wiring import Provide

from oauthx.types import OAuthException
from oauthx.models import TokenRequestParameters
from oauthx.models import TokenResponse
from .asgi import OAuthRequest
from .asgi import TokenEndpointRoute
from .asgi import TokenRequest


class ASGIAuthorizationServer(fastapi.FastAPI):

    def __init__(
        self,
        container: Container,
        token_endpoint: str | None = '/token',
        token_response_model: type[pydantic.BaseModel] = TokenResponse
    ):
        super().__init__(
            lifespan=ioc.as_lifespan(container)
        )
        self.add_exception_handler(OAuthException, self.on_oauth_exception) # type: ignore

        self.container = container
        self._wired_modules: set[str] = set()
        self._grants = functools.singledispatch(self._unsupported_grant)
        if token_endpoint is not None:
            router = fastapi.APIRouter(route_class=TokenEndpointRoute)
            router.add_api_route(
                path=token_endpoint,
                endpoint=self.token,
                methods=['POST'],
                response_model=TokenResponse,
                response_model_exclude_none=True,
                response_model_exclude_unset=True
            )
            self.include_router(router)

    async def on_oauth_exception(
        self,
        request: OAuthRequest,
        exc: OAuthException,
    ) -> fastapi.Response:
        return request.render_to_response(exc)

    def grant[T: TokenRequestParameters[Any]](
        self,
        model: type[T],
    ) -> Callable[
        [Callable[[T, Any], Awaitable[TokenResponse]]],
        Callable[[T, Any], Awaitable[TokenResponse]],
    ]:
        def decorator(func: Callable[[T, Any], Awaitable[TokenResponse]]):
            self._validate_provides(self.container, func)
            injected = inject(func)

            @functools.wraps(func)
            async def wrapper(
                params: T,
                request: fastapi.Request,
                *args: Any,
                **kwargs: Any,
            ) -> Any:
                mod = func.__module__
                if mod not in self._wired_modules:
                    self.container.wire(modules=[sys.modules[mod]])
                    self._wired_modules.add(mod)
                return await injected(params, request, *args, **kwargs)

            self._grants.register(model, wrapper) # type: ignore
            return func

        return decorator

    async def dispatch_grant(
        self,
        params: TokenRequestParameters[Any],
        request: fastapi.Request,
    ) -> Any:
        return await self._grants(params, request)

    async def token(
        self,
        request: TokenRequest,
    ) -> fastapi.Response:
        return await self.dispatch_grant(request.params, request)

    async def _unsupported_grant(
        self,
        params: TokenRequestParameters[Any],
        request: fastapi.Request,
    ) -> Any:
        raise OAuthException(
            error='unsupported_grant_type',
            description=f'Unsupported grant_type: "{params.grant_type}"',
        )

    @staticmethod
    def _validate_provides(container: Container, func: Any) -> None:
        for name, param in inspect.signature(func).parameters.items():
            if not isinstance(param.default, Provide): # type: ignore
                continue
            target = param.default.provider
            if isinstance(target, str):
                curr = container
                for part in target.split('.'):
                    if not hasattr(curr, part):
                        raise KeyError(
                            f'Provider {target!r} (for parameter {name!r}) does not exist on container.'
                        )
                    curr = getattr(curr, part)
                if not isinstance(curr, Provider):
                    raise TypeError(f'{target!r} on container is not a Provider.')