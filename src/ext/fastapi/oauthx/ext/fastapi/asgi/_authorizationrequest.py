import urllib.parse
from typing import Literal
from typing import Union

from oauthx.models import JWTSecuredAuthorizationRequestParameters
from oauthx.types import OAuthException
from ._oauthrequest import OAuthRequest


AuthorizationRequestUnion = Union[
    JWTSecuredAuthorizationRequestParameters,
]


class AuthorizationRequest(OAuthRequest[AuthorizationRequestUnion]):

    @property
    def source(self) -> Literal['body', 'query']:
        return 'query' if self.method in ('GET', 'HEAD') else 'body'

    def get_params(self, content: str) -> AuthorizationRequestUnion:
        match self._discover_authorization_request(content):
            case _:
                raise NotImplementedError

    def is_authenticating(self) -> bool:
        return False

    async def validate_basic(self) -> None:
        match self.method:
            case 'GET' | 'HEAD':
                self.validate_query()
            case 'POST':
                await self.validate_body()
            case _:
                self.on_invalid_input(
                    f'HTTP method {self.method} is not allowed.',
                    status_code=405,
                )

    @staticmethod
    def _discover_authorization_request(
        content: str,
    ) -> Literal['standard', 'request', 'request_uri']:
        has_request = False
        has_request_uri = False

        for part in content.split('&'):
            if not part:
                continue
            key_raw, sep, value_raw = part.partition('=')
            key = (
                key_raw
                if key_raw in ('request', 'request_uri')
                else urllib.parse.unquote_plus(key_raw)
            )

            if key == 'request':
                if has_request:
                    raise OAuthException('invalid_request', 'Duplicate "request" parameter.')
                if not sep or not value_raw:
                    raise OAuthException('invalid_request', 'The "request" parameter must not be empty.')
                has_request = True
            elif key == 'request_uri':
                if has_request_uri:
                    raise OAuthException('invalid_request', 'Duplicate "request_uri" parameter.')
                if not sep or not value_raw:
                    raise OAuthException('invalid_request', 'The "request_uri" parameter must not be empty.')
                has_request_uri = True

            if has_request and has_request_uri:
                raise OAuthException(
                    'invalid_request',
                    'The "request" and "request_uri" parameters MUST NOT be used together.',
                )

        if has_request:
            return 'request'
        if has_request_uri:
            return 'request_uri'
        return 'standard'