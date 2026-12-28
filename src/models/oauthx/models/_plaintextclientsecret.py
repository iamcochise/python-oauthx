from typing import ClassVar

import pydantic

from oauthx.types import ClientAuthenticationMethod
from ._abstractclientcredential import AbstractClientCredential


class PlainTextClientSecret(AbstractClientCredential):
    """A plain-text client secret."""
    __module__: str = 'oauthx.models'
    __methods__: ClassVar[set[ClientAuthenticationMethod]] = {
        ClientAuthenticationMethod.CLIENT_SECRET_BASIC,
        ClientAuthenticationMethod.CLIENT_SECRET_JWT,
        ClientAuthenticationMethod.CLIENT_SECRET_POST
    }

    secret: pydantic.SecretStr = pydantic.Field(
        default=...
    )