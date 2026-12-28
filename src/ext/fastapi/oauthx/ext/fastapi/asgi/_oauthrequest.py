from typing import ClassVar
from typing import Generic
from typing import Literal
from typing import NoReturn
from typing import TypeVar
from typing import TYPE_CHECKING

import fastapi
import pydantic
from libcanonical.utils.http import MediaTypeSelector

from oauthx.models import RequestContext
from oauthx.models import RequestParameters
from oauthx.types import AuthorizationServerEndpointType
from oauthx.types import OAuthException
if TYPE_CHECKING:
    from oauthx.ext.fastapi import ASGIAuthorizationServer


T = TypeVar('T', default=RequestParameters)


class OAuthRequest(fastapi.Request, Generic[T]):
    __accepts__: ClassVar[str | None] = None
    __content_type__: ClassVar[str] = 'application/x-www-form-urlencoded'
    __endpoint__: ClassVar[AuthorizationServerEndpointType]
    __extra_headers__: ClassVar[tuple[tuple[str, str], ...]] = tuple()
    __source__: ClassVar[Literal['body', 'query']]
    app: 'ASGIAuthorizationServer' # type: ignore

    @property
    def context(self) -> RequestContext:
        return self.state.context

    @property
    def params(self) -> T:
        return self.state.oauth_params

    @property
    def source(self) -> Literal['body', 'query']:
        return self.__source__

    def can_client_authenticate(self) -> bool:
        """Return a boolean indicating if client authentication may be used with
        the current endpoint.
        """
        return self.__endpoint__.can_client_authenticate()

    def get_params(self, content: str) -> T:
        """Return the :class:`~oauthx.models.RequestParameters` instance
        for this request class.

        The `content` argument is either the request body or the undecoded
        query parameters.
        """
        raise NotImplementedError

    def is_authenticating(self) -> bool:
        """Return ``True`` if the client is attempting to authenticate."""
        raise NotImplementedError

    def on_invalid_input(self, description: str, status_code: int = 400) -> NoReturn:
        raise OAuthException(
            error='invalid_request',
            description=description,
            status_code=status_code
        )

    def render_to_response(self, exc: OAuthException) -> fastapi.Response:
        match self.context.redirect_uri is not None:
            case False:
                return fastapi.responses.JSONResponse(
                    headers={
                        # REQUIREMENT: RFC6749
                        'Cache-Control': 'no-store'
                    },
                    status_code=exc.status_code,
                    content=exc.to_dict()
                )
            case True:
                raise NotImplementedError

    async def validate_basic(self) -> None:
        # Validate that the client accepts the specified response type:
        if self.__accepts__:
            selector = MediaTypeSelector({self.__accepts__})
            if not (media_type := selector.select(self.headers.get('Accept', '*/*'))):
                self.on_invalid_input(
                    'The authorization server is unable to satisfy the media type '
                    f'specified by the Accept header. Use {self.__accepts__} '
                    'instead.',
                    status_code=406
                )
            assert media_type == self.__accepts__

        match self.__source__:
            case 'query':
                self.validate_query()
            case 'body':
                await self.validate_body()

    async def validate_body(self) -> None:
        selector = MediaTypeSelector({self.__content_type__})
        if not (media_type := selector.select(self.headers.get('Content-Type'))):
            self.on_invalid_input(
                'A request to this endpoint requires a body with content '
                f'type {self.__content_type__}.',
                status_code=415
            )
        assert media_type == self.__content_type__
        self._set_params(await self.body())

    def validate_query(self) -> None:
        self._set_params(self.url.query)

    def _set_params(self, content: bytes | str) -> None:
        try:
            if isinstance(content, bytes):
                content = bytes.decode(content, 'utf-8')
            self.state.oauth_params = self.get_params(content)
        except (pydantic.ValidationError, ValueError, UnicodeDecodeError) as exc:
            if isinstance(exc, UnicodeDecodeError):
                raise OAuthException(
                    error='invalid_request',
                    description='The request body must be encoded as UTF-8'
                )
            elif not isinstance(exc, pydantic.ValidationError):
                raise OAuthException(
                    error='invalid_request',
                    description=(
                        'The request is missing a required parameter, includes an invalid '
                        'parameter value, includes a parameter more than once, or is otherwise '
                        'malformed.'
                    )
                )

            # Iterate errors and simply raise the first oauth error.
            for error in exc.errors():
                if not str.startswith((code := error.get('type', '')), 'oauth_'):
                    continue
                # All errors raised are a valid OAuth error code.
                raise OAuthException(
                    error=str.removeprefix(code, 'oauth_'),
                    description=error['msg']
                )
            else:
                raise OAuthException(
                    error='invalid_request',
                    description=(
                        'The request is missing a required parameter, includes an invalid '
                        'parameter value, includes a parameter more than once, or is otherwise '
                        'malformed.'
                    )
                )

    def __repr__(self):
        return f'<{type(self).__name__}(client_id: {self.context.client_id})>'