import contextlib
import functools
import inspect
import logging
import sys
from collections.abc import Awaitable
from collections.abc import Callable
from typing import cast
from typing import Any
from typing import Self

import fastapi
import pydantic
from aegisx.ext import ioc
from dependency_injector.containers import Container
from dependency_injector.errors import Error as DependencyError
from dependency_injector.providers import Provider
from dependency_injector.wiring import inject
from dependency_injector.wiring import Provide
from starlette.datastructures import MutableHeaders
from starlette.types import Message
from starlette.types import Receive
from starlette.types import Scope
from starlette.types import Send

from oauthx.bases import AbstractAuthorizationBackend
from oauthx.bases import AbstractStorageBackend
from oauthx.protocols import IOAuthContainer
from oauthx.types import OAuthException
from oauthx.models import TokenRequestParameters
from oauthx.models import TokenResponse
from .asgi import OAuthRequest
from .asgi import TokenEndpointRoute
from .asgi import TokenRequest


logger = logging.getLogger('uvicorn')


class ASGIAuthorizationServer(fastapi.FastAPI):
    container: ioc.containers.Container

    @property
    def root_domain(self) -> str:
        return self._root_domain

    def __init__(
        self,
        *,
        root_domain: str,
        container: IOAuthContainer,
        token_endpoint: str | None = '/token',
        token_response_model: type[pydantic.BaseModel] = TokenResponse
    ):
        # Ensure that all dependencies are valid and wire the oautx
        # packages.
        container.wire(modules=['oauthx'])
        container.check_dependencies()

        self._root_domain = root_domain
        self._wired_modules: set[str] = set()
        self._grants = functools.singledispatch(self._unsupported_grant)
        super().__init__(
            dependencies=[fastapi.Depends(self.validate_request, scope='request')],
            lifespan=self.lifespan
        )
        self.add_exception_handler(DependencyError, self.on_dependency_error) # type: ignore
        self.add_exception_handler(AbstractStorageBackend.DoesNotExist, self.on_does_not_exist) # type: ignore
        self.add_exception_handler(OAuthException, self.on_oauth_exception) # type: ignore
        self.add_exception_handler(NotImplementedError, self.on_not_implemented) # type: ignore
        self.add_exception_handler(Exception, self.on_uncaught_exception) # type: ignore

        self.container = cast(ioc.containers.Container, container)
        if token_endpoint is not None:
            router = fastapi.APIRouter(route_class=TokenEndpointRoute)
            router.add_api_route(
                path=token_endpoint,
                endpoint=self.token,
                methods=['POST'],
                response_model=token_response_model,
                response_model_exclude_none=True,
                response_model_exclude_unset=True
            )
            self.include_router(router)

    # HTTP level functions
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
            return injected

        return decorator

    async def dispatch_grant(
        self,
        params: TokenRequestParameters[Any],
        request: fastapi.Request,
    ) -> Any:
        return await self._grants(params, request)

    @contextlib.asynccontextmanager
    async def lifespan(self, app: Self):
        async with ioc.as_lifespan(self.container)(app):
            yield

    async def on_dependency_error(
        self,
        request: OAuthRequest,
        exc: DependencyError
    ) -> fastapi.Response:
        logger.critical('%s', exc)
        return await self.on_uncaught_exception(request, exc)

    async def on_does_not_exist(
        self,
        request: OAuthRequest,
        exc: AbstractStorageBackend.DoesNotExist
    ) -> fastapi.Response:
        return fastapi.Response(status_code=404)

    async def on_not_implemented(
        self,
        request: OAuthRequest,
        exc: NotImplementedError,
    ) -> fastapi.Response:
        match bool(exc.args):
            case True:
                msg = exc.args[0]
                logger.critical('%s', msg)
            case False:
                logger.exception('Uncaught %s', type(exc).__name__)
        return await self.on_uncaught_exception(request, exc)

    async def on_oauth_exception(
        self,
        request: fastapi.Request,
        exc: OAuthException,
    ) -> fastapi.Response:
        if isinstance(request, OAuthRequest):
            return request.render_to_response(exc)
        
        return fastapi.responses.JSONResponse(
            status_code=exc.status_code,
            content=exc.to_dict(),
            headers={'Cache-Control': 'no-store'},
        )

    async def on_uncaught_exception(
        self,
        request: OAuthRequest,
        exc: Exception
    ):
        if getattr(request, 'redirect_uri', None):
            raise NotImplementedError
        return fastapi.responses.JSONResponse(
            status_code=500,
            content={
                'error': 'server_error',
                'error_description': (
                    'The authorization server encountered an unexpected condition that '
                    'prevented it from fulfilling the request.'
                )
            }
        )

    async def token(
        self,
        request: TokenRequest,
    ) -> fastapi.Response:
        return await self.dispatch_grant(request.params, request)

    async def validate_request(
        self,
        request: OAuthRequest,
        backend: AbstractAuthorizationBackend[OAuthRequest] = ioc.Injected('backend')
    ) -> None:
        await backend.validate_request(request)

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

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope['type'] != 'http':
            await super().__call__(scope, receive, send)
            return

        async def send_wrapper(message: Message) -> None:
            if message['type'] == 'http.response.start':
                headers = MutableHeaders(scope=message)
                headers.setdefault('Cache-Control', 'no-store')
                headers.setdefault('Pragma', 'no-cache')
                headers.setdefault('Referrer-Policy', 'no-referrer')
                headers.setdefault(
                    'Strict-Transport-Security',
                    'max-age=31536000; includeSubDomains',
                )
                headers.setdefault('X-Content-Type-Options', 'nosniff')

                route = scope.get('route')
                req_cls = getattr(route, 'request_class', None)
                for k, v in getattr(req_cls, '__extra_headers__', ()):
                    headers.setdefault(k, v)
            await send(message)

        await super().__call__(scope, receive, send_wrapper)