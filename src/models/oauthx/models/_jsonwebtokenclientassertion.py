import functools
from typing import Literal

from oauthx.types import ClientAuthenticationMethod
from oauthx.types import JOSECompactEncoded
from ._abstractclientassertion import AbstractClientAssertion


class JSONWebTokenClientAssertion(
    AbstractClientAssertion[
        Literal['urn:ietf:params:oauth:client-assertion-type:jwt-bearer'],
        JOSECompactEncoded
    ]
):
    """Represents an :rfc:`10070` JSON Web Token (JWT) OAuth 2.x client
    assertion.
    """
    __module__: str = 'oauthx.models'

    @functools.cached_property
    def auth_method(self) -> ClientAuthenticationMethod:
        match self.ass.alg:
            case 'HS256' | 'HS384' | 'HS512':
                m = ClientAuthenticationMethod.CLIENT_SECRET_JWT
            case _:
                m = ClientAuthenticationMethod.PRIVATE_KEY_JWT
        return m