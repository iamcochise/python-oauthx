import functools
import urllib.parse
from typing import Any

import pydantic
import pydantic_core

from oauthx.types import GrantTypeEnum
from oauthx.types import IssuerField
from oauthx.types import ProprietaryGrantType
from ._tokenexchangerequest import TokenExchangeRequest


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
    issuer: IssuerField = pydantic.Field(
        default=...
    )

    #: URL of the authorization server's authorization endpoint (:rfc:`6749`).
    #: This is REQUIRED unless no grant types are supported that use the
    #: authorization endpoint.
    authorization_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: URL of the authorization server's token endpoint (:rfc:`6749`). This is
    #: REQUIRED unless only the implicit grant type is supported.
    token_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: URL of the authorization server's `JWK Set document`_. The referenced document
    #: contains the signing key(s) the client uses to validate signatures from the
    #: authorization server. This URL MUST use the "https" scheme.  The JWK Set
    #: MAY also contain the server's encryption key or keys, which are used by
    #: clients to encrypt requests to the server.  When both signing and encryption
    #: keys are made available, a ``use`` (public key use) parameter value is REQUIRED
    #: for all keys in the referenced JWK Set to indicate each key's intended usage.
    jwks_uri: str | None = pydantic.Field(
        default=None
    )

    #: OPTIONAL. URL of the authorization server's OAuth 2.0 Dynamic Client Registration
    #: endpoint (:rfc`7591`).
    registration_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: RECOMMENDED. JSON array containing a list of the OAuth 2.0 (:rfc:`6749`) ``scope``
    #: values that this authorization server supports. Servers MAY choose not to advertise
    #: some supported scope values even when this parameter is used.
    scopes_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: REQUIRED. JSON array containing a list of the OAuth 2.0 "response_type" values
    #: that this authorization server supports. The array values used are the same as
    #: those used with the ``response_types`` parameter defined by *OAuth 2.0 Dynamic
    #: Client Registration Protocol* (:rfc:`7591`).
    response_types_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: OPTIONAL. JSON array containing a list of the OAuth 2.0 ``response_mode`` values
    #: that this authorization server supports, as specified in `OAuth 2.0 Multiple Response
    #: Type Encoding Practices`_. If omitted, the default is ``["query", "fragment"]``.
    #: The response mode value ``form_post`` is also defined in `OAuth 2.0 Form Post Response Mode`_.
    response_modes_supported: list[str] = pydantic.Field(
        default_factory=lambda: ['query', 'fragment']
    )

    #: **OPTIONAL.** JSON array containing a list of the OAuth 2.0 grant type
    #: values that this authorization server supports. The array values
    #: used are the same as those used with the ``grant_types`` parameter
    #: defined by **OAuth 2.0 Dynamic Client Registration Protocol** (:rfc:`7591`).
    #: If omitted, the default value is ``["authorization_code", "implicit"]``.
    grant_types_supported: list[GrantTypeEnum | ProprietaryGrantType] = pydantic.Field(
        default_factory=lambda: [GrantTypeEnum.AUTHORIZATION_CODE, GrantTypeEnum.IMPLICIT]
    )

    #: OPTIONAL. JSON array containing a list of client authentication methods supported
    #: by this token endpoint.  Client authentication method values are used in the
    #: ``token_endpoint_auth_method`` parameter defined in Section 2 of :rfc:`7591``. If
    #: omitted, the default is ``client_secret_basic`` -- the HTTP Basic Authentication
    #: Scheme specified in Section 2.3.1 of OAuth 2.0 (:rfc:`6749`).
    token_endpoint_auth_methods_supported: list[str] = pydantic.Field(
        default_factory=lambda: ['client_secret_basic']
    )

    #: OPTIONAL. JSON array containing a list of the JWS signing algorithms (``alg`` values)
    #: supported by the token endpoint for the signature on the _`JSON Web Token`_ used to
    #: authenticate the client at the token endpoint for the ``private_key_jwt`` and
    #: ``client_secret_jwt`` authentication methods.  This metadata entry MUST be present
    #: if either of these authentication methods are specified in the
    #: :attr:`token_endpoint_auth_methods_supported` entry.  No default algorithms are implied
    #: if this entry is omitted.  Servers SHOULD support ``RS256``.  The value ``none`` MUST NOT be used.
    token_endpoint_auth_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: OPTIONAL. URL of a page containing human-readable information that developers might want or
    #: need to know when using the authorization server.  In particular, if the authorization server
    #: does not support Dynamic Client Registration, then information on how to register clients needs
    #: to be provided in this documentation.
    service_documentation: str | None = pydantic.Field(
        default=None
    )

    #: OPTIONAL. Languages and scripts supported for the user interface, represented as a JSON array
    #: of language tag values from BCP 47 (:rfc`5646`).  If omitted, the set of supported languages
    #: and scripts is unspecified.
    ui_locales_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: OPTIONAL. URL that the authorization server provides to the person registering the client to
    #: read about the authorization server's requirements on how the client can use the data provided
    #: by the authorization server. The registration process SHOULD display this URL to the person
    #: registering the client if it is given. As described in Section 5 of :rfc:`8414`, despite the
    #: identifier ``op_policy_uri`` appearing to be OpenID-specific, its usage in this specification
    #: is actually referring to a general OAuth 2.0 feature that is not specific to OpenID Connect.
    op_policy_uri: str | None = pydantic.Field(
        default=None
    )

    #: OPTIONAL. URL that the authorization server provides to the person registering the client to
    #: read about the authorization server's terms of service.  The registration process SHOULD
    #: display this URL to the person registering the client if it is given.  As described in Section 5,
    #: of :rfc:`8414` despite the identifier ``op_tos_uri``, appearing to be OpenID-specific, its usage
    #: in this specification is actually referring to a general OAuth 2.0 feature that is not specific
    #: to OpenID Connect.
    op_tos_uri: str | None = pydantic.Field(
        default=None
    )

    #: OPTIONAL. URL of the authorization server's OAuth 2.0 revocation endpoint (:rfc:`7009`).
    revocation_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: OPTIONAL. JSON array containing a list of the JWS signing algorithms (`alg`` values) supported
    #: by the revocation endpoint for the signature on the `JSON Web Token`_ used to authenticate the
    #: client at the revocation endpoint for the ``private_key_jwt`` and ``client_secret_jwt`` authentication
    #: methods.  This metadata entry MUST be present if either of these authentication methods are specified
    #: in the "revocation_endpoint_auth_methods_supported" entry.  No default algorithms are implied if
    #: this entry is omitted.  The value ``none`` MUST NOT be used.
    revocation_endpoint_auth_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: OPTIONAL. URL of the authorization server's OAuth 2.0 introspection endpoint (:rfc`7662`).
    introspection_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: OPTIONAL. JSON array containing a list of the JWS signing algorithms (``alg`` values) supported
    #: by the introspection endpoint for the signature on the `JSON Web Token`_ used to authenticate the
    #: client at the introspection endpoint for the ``private_key_jwt`` and ``client_secret_jwt``
    #: authentication methods.  This metadata entry MUST be present if either of these authentication
    #: methods are specified in the :attr:`introspection_endpoint_auth_methods_supported` entry. No
    #: default algorithms are implied if this entry is omitted. The value ``none`` MUST NOT be used.
    introspection_endpoint_auth_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: OPTIONAL. JSON array containing a list of Proof Key for Code Exchange (PKCE) (:rfc:`7636`) code
    #: challenge methods supported by this authorization server. Code challenge method values are used
    #: in the `code_challenge_method` parameter defined in Section 4.3 of rfc:`7636`.  The valid code
    #: challenge method values are those registered in the `IANA PKCE Code Challenge Methods registry`_.
    #: If omitted, the authorization server does not support PKCE.
    code_challenge_methods_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: A JWT containing metadata values about the authorization server as claims.  This is a string value
    #: consisting of the entire signed JWT.  A ``signed_metadata`` metadata value SHOULD NOT appear as a
    #: claim in the JWT.
    signed_metadata: str | None = pydantic.Field(
        default=None
    )

    @pydantic.model_validator(mode='after')
    def _validate_issuer(self, info: pydantic.ValidationInfo):
        if info.context:
            if (iss := info.context.get('issuer')) and self.issuer != iss:
                raise pydantic_core.PydanticCustomError(
                    'oauth_invalid_parameter',
                    'The "issuer" in metadata MUST match the requested issuer URL.'
                )
        return self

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

    #@pydantic.model_validator(mode='after')
    #def _validate_token_endpoint_required(self):
    #    if self.token_endpoint is None and set(self.grant_types_supported) != {GrantTypeEnum.IMPLICIT}:
    #        raise pydantic_core.PydanticCustomError(
    #            'oauth_required_parameter_missing',
    #            'The "token_endpoint" parameter is REQUIRED unless only the '
    #            '"implicit" grant type is supported.'
    #        )
    #    return self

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