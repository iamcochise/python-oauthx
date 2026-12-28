import functools
from typing import ClassVar
from typing import Literal
from urllib.parse import urlsplit

import pydantic
import pydantic_core
from aegisx.ext.jws import JSONWebSignature

from oauthx.types import Encoding
from oauthx.types import OAuthException
from oauthx.types import ProprietaryTokenType
from oauthx.types import ScopeType
from oauthx.types import TokenTypeEnum
from ._tokenrequestparameters import TokenRequestParameters


class TokenExchangeRequestParameters(
    TokenRequestParameters[
        Literal['urn:ietf:params:oauth:grant-type:token-exchange']
    ]
):
    """Represents a Token Exchange Request as specified in :rfc:`8693`."""
    __module__: str = 'oauthx.models'
    __encoding__ = Encoding.FORM
    JWT_TOKEN_TYPES: ClassVar[set[TokenTypeEnum]] = {
        TokenTypeEnum.JWT,
        TokenTypeEnum.ID_TOKEN
    }

    #: **OPTIONAL.** A URI that indicates the target service or resource where the
    #: client intends to use the requested security token. This enables the
    #: authorization server to apply policy as appropriate for the target, such
    #: as determining the type and content of the token to be issued or if and
    #: how the token is to be encrypted. In many cases, a client will not have
    #: knowledge of the logical organization of the systems with which it
    #: interacts and will only know a URI of the service where it intends to
    #: use the token. The resource parameter allows the client to indicate to
    #: the authorization server where it intends to use the issued token by
    #: providing the location, typically as an https URL, in the token exchange
    #: request in the same form that will be used to access that resource.
    #: The authorization server will typically have the capability to map from
    #: a resource URI value to an appropriate policy. The value of the resource
    #: parameter MUST be an absolute URI, as specified by Section 4.3 of :rfc:`3986`,
    #: that MAY include a query component and MUST NOT include a fragment
    #: component. Multiple resource parameters may be used to indicate that the
    #: issued token is intended to be used at the multiple resources listed. See
    #: :rfc:`8707` for additional background and uses of the resource parameter.
    resource: list[str] = pydantic.Field(
        default_factory=list
    )

    #: **OPTIONAL.** The logical name of the target service where the client
    #: intends to use the requested security token. This serves a purpose
    #: similar to the resource parameter but with the client providing a logical
    #: name for the target service. Interpretation of the name requires that the
    #: value be something that both the client and the authorization server
    #: understand. An OAuth client identifier, a SAML entity identifier, and an
    #: OpenID Connect Issuer Identifier are examples of things that might be used
    #: as audience parameter values. However, audience values used with a given
    #: authorization server must be unique within that server to ensure that they
    #: are properly interpreted as the intended type of value. Multiple audience
    #: parameters may be used to indicate that the issued token is intended to be
    #: used at the multiple audiences listed. The audience and resource parameters
    #: may be used together to indicate multiple target services with a mix of
    #: logical names and resource URIs.
    audience: list[str] = pydantic.Field(
        default_factory=list
    )

    #: **OPTIONAL.** A list of space-delimited, case-sensitive strings, as defined in
    #: Section 3.3 of :rfc:`6749`, that allow the client to specify the desired scope
    #: of the requested security token in the context of the service or resource where
    #: the token will be used. The values and associated semantics of scope are service
    #: specific and expected to be described in the relevant service documentation.
    scope: ScopeType | None = pydantic.Field(
        default=None
    )

    #: **OPTIONAL.** An identifier, as described in Section 3 of :rfc:`8693`,
    #: for the type of the requested security token. If the requested type
    #: is unspecified, the issued token type is at the discretion of the
    #: authorization server and may be dictated by knowledge of the requirements
    #: of the service or resource indicated by the resource or audience parameter.
    requested_token_type: TokenTypeEnum | ProprietaryTokenType | None = pydantic.Field(
        default=None
    )

    #: **REQUIRED.** A security token that represents the identity of the party on
    #: behalf of whom the request is being made. Typically, the subject of this
    #: token will be the subject of the security token issued in response to the
    #: request.
    subject_token: str = pydantic.Field(
        default=...,
        min_length=1
    )

    #: **REQUIRED.** An identifier, as described in Section 3 of :rfc:`8693`, that
    #: indicates the type of the security token in the :attr:`subject_token` parameter.
    subject_token_type: TokenTypeEnum | ProprietaryTokenType = pydantic.Field(
        default=...
    )

    #: **OPTIONAL.** A security token that represents the identity of the acting party.
    #: Typically, this will be the party that is authorized to use the requested security
    #: token and act on behalf of the subject.
    actor_token: str | None = pydantic.Field(
        default=None,
        min_length=1
    )

    #: An identifier, as described in Section 3 of :rfc:`8693`, that indicates the type
    #: of the security token in the :attr:`actor_token` parameter. This is REQUIRED when the
    #: :attr:`actor_token` parameter is present in the request but MUST NOT be included
    #: otherwise.
    actor_token_type: TokenTypeEnum | ProprietaryTokenType | None = pydantic.Field(
        default=None
    )

    @functools.cached_property
    def subject_jws(self) -> JSONWebSignature | None:
        """A :class:`~aegisx.ext.jws.JSONWebSignature`, if :attr:`subject_token_type` indicates
        a JSON Web Token (JWT) and :attr:`subject_token` contained valid compact encoding.
        """
        if self.subject_token_type not in self.JWT_TOKEN_TYPES\
        or isinstance(self.subject_token_type, ProprietaryTokenType):
            return None
        assert self.subject_token_type in self.JWT_TOKEN_TYPES
        try:
            return JSONWebSignature.model_validate_compact(self.subject_token)
        except (pydantic.ValidationError, ValueError):
            raise OAuthException(
                'invalid_request',
                'The "subject_token" parameter must be a valid compact encoded '
                'JSON Web Signature (JWS).',
                status_code=400
            )

    @pydantic.field_validator('resource')
    @classmethod
    def _validate_resource_uris(cls, v: list[str]) -> list[str]:
        for uri in v:
            parsed = urlsplit(uri)
            if not parsed.scheme or parsed.fragment:
                raise pydantic_core.PydanticCustomError(
                    'oauth_invalid_request',
                    'Each "resource" parameter MUST be an absolute URI without a fragment component.'
                )
        return v

    @pydantic.model_validator(mode='after')
    def _validate_actor_token(self):
        if self.actor_token is not None and self.actor_token_type is None:
            raise pydantic_core.PydanticCustomError(
                'oauth_invalid_request',
                'The "actor_token_type" parameter is required with "actor_token".'
            )
        if self.actor_token_type is not None and self.actor_token is None:
            raise pydantic_core.PydanticCustomError(
                'oauth_invalid_request',
                'The "actor_token_type" parameter MUST NOT be included without "actor_token".'
            )
        return self