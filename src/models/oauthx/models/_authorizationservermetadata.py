import functools
import urllib.parse
from typing import Any

import pydantic
import pydantic_core

from oauthx.types import GrantTypeEnum
from oauthx.models import TokenExchangeRequest
from oauthx.types import ProprietaryGrantType


class AuthorizationServerMetadata(pydantic.BaseModel):
    """Represents the Authorization Server Metadata object as defined in
    :rfc:`8414`.
    """
    #: **REQUIRED.** The authorization server's issuer identifier, which is a
    #: URL that uses the ``https`` scheme and has no query or fragment components.
    #: Authorization server metadata is published at a location that is
    #: ``.well-known`` according to :rfc:`8615` derived from this issuer
    #: identifier, as described in Section 3 of :rfc:`8414`. The issuer
    #: identifier is used to prevent authorization server mix-up attacks,
    #: as described in :rfc:`9207`.
    issuer: str = pydantic.Field(
        default=...
    )

    #: URL of the authorization server's token endpoint :rfc:`6749`. This is
    #: REQUIRED unless only the implicit grant type is supported.
    token_endpoint: str | None = None

    #: **OPTIONAL.** JSON array containing a list of the OAuth 2.0 grant type
    #: values that this authorization server supports. The array values
    #: used are the same as those used with the ``grant_types`` parameter
    #: defined by **OAuth 2.0 Dynamic Client Registration Protocol** (:rfc:`7591`).
    #: If omitted, the default value is ``["authorization_code", "implicit"]``.
    grant_types_supported: list[GrantTypeEnum | ProprietaryGrantType] = pydantic.Field(
        default_factory=lambda: [GrantTypeEnum.AUTHORIZATION_CODE, GrantTypeEnum.IMPLICIT]
    )

    @pydantic.field_validator('issuer')
    @classmethod
    def _validate_issuer(cls, v: str) -> str:
        parsed = urllib.parse.urlsplit(v)
        if parsed.scheme != 'https' or not parsed.netloc or parsed.query or parsed.fragment:
            raise pydantic_core.PydanticCustomError(
                'oauth_invalid_parameter',
                'The "issuer" MUST be an https URL without query or fragment components.'
            )
        return v

    @pydantic.field_validator('token_endpoint')
    @classmethod
    def _validate_token_endpoint(cls, v: str | None) -> str | None:
        if v is None:
            return None
        parsed = urllib.parse.urlsplit(v)
        if parsed.scheme != 'https' or not parsed.netloc or parsed.fragment:
            raise pydantic_core.PydanticCustomError(
                'oauth_invalid_parameter',
                'The "token_endpoint" MUST be an https URL without a fragment component.'
            )
        return v

    @pydantic.model_validator(mode='after')
    def _validate_token_endpoint_required(self):
        if self.token_endpoint is None and set(self.grant_types_supported) != {GrantTypeEnum.IMPLICIT}:
            raise pydantic_core.PydanticCustomError(
                'oauth_required_parameter_missing',
                'The "token_endpoint" is REQUIRED unless only the "implicit" grant type is supported.'
            )
        return self

    @functools.singledispatchmethod
    def endpoint_url(self, obj: Any) -> str:
        raise NotImplementedError(
            f'Cannot determine endpoint URL for {type(obj).__name__}'
        )

    @endpoint_url.register
    def _(self, _: TokenExchangeRequest) -> str:
        if self.token_endpoint is None:
            raise ValueError('The token endpoint URL is not known.')
        return self.token_endpoint