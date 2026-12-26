from ._authorizationrequest import AuthorizationRequest
from ._oauthrequest import OAuthRequest
from ._tokenrequest import TokenRequest
from ._utils import oauth_route_class


__all__: list[str] = [
    'AuthorizationRequest',
    'OAuthRequest',
    'TokenRequest',
    'TokenEndpointRoute'
]


TokenEndpointRoute = oauth_route_class(TokenRequest)