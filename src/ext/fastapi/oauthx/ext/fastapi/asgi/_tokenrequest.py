import urllib.parse
from typing import Union

from oauthx.models import DeviceCodeTokenRequestParameters
from oauthx.models import TokenExchangeRequestParameters
from oauthx.types import GrantTypeEnum
from oauthx.types import OAuthException
from oauthx.types import AuthorizationServerEndpointType
from ._oauthrequest import OAuthRequest


TokenRequestUnion = Union[
    DeviceCodeTokenRequestParameters,
    TokenExchangeRequestParameters,
]


class TokenRequest(OAuthRequest[TokenRequestUnion]):
    __accepts__ = 'application/json'
    __endpoint__ = AuthorizationServerEndpointType.TOKEN
    __source__ = 'body'

    @property
    def client_id(self) -> str | None:
        return self.params.client_id

    @staticmethod
    def _extract_grant_type(content: str) -> str:
        found: list[str] = []
        for part in content.split('&'):
            key, sep, value = part.partition('=')
            if not sep:
                continue
            if key == 'grant_type' or urllib.parse.unquote_plus(key) == 'grant_type':
                found.append(urllib.parse.unquote_plus(value))

        if not found or not found[0]:
            raise OAuthException('invalid_request', 'Missing "grant_type" parameter.')
        # REQUIREMENT: RFC6749, Section 3.2
        if len(found) > 1:
            raise OAuthException('invalid_request', 'Duplicate "grant_type" parameter.')
        return found[0]

    def get_params(self, content: str) -> TokenRequestUnion:
        grant_type = self._extract_grant_type(content)
        match grant_type:
            case GrantTypeEnum.TOKEN_EXCHANGE:
                cls = TokenExchangeRequestParameters
            case _:
                raise NotImplementedError
        return cls.model_validate_form(content)

    def is_authenticating(self) -> bool:
        return self.params.is_authenticating()\
            or bool(self.headers.get('Authorization'))