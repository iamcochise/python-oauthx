import functools
import urllib.parse
from typing import cast
from typing import Any

import pydantic
import pydantic_core

from oauthx.types import ClientAuthenticationMethod
from oauthx.types import GrantTypeEnum
from oauthx.types import IssuerField
from oauthx.types import IssuerMismatch
from oauthx.types import PKCEChallengeMethod
from oauthx.types import ProprietaryGrantType
from oauthx.types import ResponseModeEnum
from oauthx.types import ResponseTypeEnum
from oauthx.types import ResponseTypeField
from oauthx.types import SubjectIdentifier
from ._tokenexchangerequestparameters import TokenExchangeRequestParameters


class AuthorizationServerMetadata(pydantic.BaseModel):
    """Represents the Authorization Server Metadata object as defined in
    :rfc:`8414` and its optional extensions specified in the `IANA OAuth
    Parameters Registry`_. It is a metadata format that an OAuth 2.0 client
    can use to obtain the information needed to interact with an OAuth 2.0
    authorization server, including its endpoint locations and authorization
    server capabilities.
    """
    __module__: str = 'oauthx.models'

    #: The authorization server's issuer identifier, which is a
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

    #: URL of the authorization server's JWK Set document (:rfc:`7517`). The referenced document
    #: contains the signing key(s) the client uses to validate signatures from the
    #: authorization server. This URL MUST use the "https" scheme. The JWK Set
    #: MAY also contain the server's encryption key or keys, which are used by
    #: clients to encrypt requests to the server. When both signing and encryption
    #: keys are made available, a ``use`` (public key use) parameter value is REQUIRED
    #: for all keys in the referenced JWK Set to indicate each key's intended usage.
    jwks_uri: str | None = pydantic.Field(
        default=None
    )

    #: URL of the authorization server's OAuth 2.0 Dynamic Client Registration
    #: endpoint (:rfc:`7591`).
    registration_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing a list of the OAuth 2.0 (:rfc:`6749`) ``scope``
    #: values that this authorization server supports. Servers MAY choose not to advertise
    #: some supported scope values even when this parameter is used.
    scopes_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the OAuth 2.0 "response_type" values
    #: that this authorization server supports. The array values used are the same as
    #: those used with the ``response_types`` parameter defined by OAuth 2.0 Dynamic
    #: Client Registration Protocol (:rfc:`7591`).
    response_types_supported: list[ResponseTypeField] = pydantic.Field(
        default_factory=lambda: cast(list[ResponseTypeEnum], [])
    )

    #: JSON array containing a list of the OAuth 2.0 ``response_mode`` values
    #: that this authorization server supports, as specified in `OAuth 2.0 Multiple Response
    #: Type Encoding Practices`_. If omitted, the default is ``["query", "fragment"]``.
    #: The response mode value ``form_post`` is also defined in `OAuth 2.0 Form Post Response Mode`_.
    response_modes_supported: list[ResponseModeEnum] = pydantic.Field(
        default_factory=lambda: [ResponseModeEnum.QUERY, ResponseModeEnum.FRAGMENT]
    )

    #: JSON array containing a list of the OAuth 2.0 grant type
    #: values that this authorization server supports. The array values
    #: used are the same as those used with the ``grant_types`` parameter
    #: defined by **OAuth 2.0 Dynamic Client Registration Protocol** (:rfc:`7591`).
    #: If omitted, the default value is ``["authorization_code", "implicit"]``.
    grant_types_supported: list[GrantTypeEnum | ProprietaryGrantType] = pydantic.Field(
        default_factory=lambda: [GrantTypeEnum.AUTHORIZATION_CODE, GrantTypeEnum.IMPLICIT]
    )

    #: JSON array containing a list of client authentication methods supported
    #: by this token endpoint. Client authentication method values are used in the
    #: ``token_endpoint_auth_method`` parameter defined in Section 2 of :rfc:`7591`. If
    #: omitted, the default is ``client_secret_basic`` -- the HTTP Basic Authentication
    #: Scheme specified in Section 2.3.1 of OAuth 2.0 (:rfc:`6749`).
    token_endpoint_auth_methods_supported: list[ClientAuthenticationMethod] = pydantic.Field(
        default_factory=lambda: [ClientAuthenticationMethod.CLIENT_SECRET_BASIC]
    )

    #: JSON array containing a list of the JWS signing algorithms (``alg`` values)
    #: supported by the token endpoint for the signature on the JSON Web Token used to
    #: authenticate the client at the token endpoint for the ``private_key_jwt`` and
    #: ``client_secret_jwt`` authentication methods. This metadata entry MUST be present
    #: if either of these authentication methods are specified in the
    #: :attr:`token_endpoint_auth_methods_supported` entry. No default algorithms are implied
    #: if this entry is omitted. Servers SHOULD support ``RS256``. The value ``none`` MUST NOT be used.
    token_endpoint_auth_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: URL of a page containing human-readable information that developers might want or
    #: need to know when using the authorization server. In particular, if the authorization server
    #: does not support Dynamic Client Registration, then information on how to register clients needs
    #: to be provided in this documentation.
    service_documentation: str | None = pydantic.Field(
        default=None
    )

    #: Languages and scripts supported for the user interface, represented as a JSON array
    #: of language tag values from BCP 47 (:rfc:`5646`). If omitted, the set of supported languages
    #: and scripts is unspecified.
    ui_locales_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: URL that the authorization server provides to the person registering the client to
    #: read about the authorization server's requirements on how the client can use the data provided
    #: by the authorization server. The registration process SHOULD display this URL to the person
    #: registering the client if it is given. As described in Section 5 of :rfc:`8414`, despite the
    #: identifier ``op_policy_uri`` appearing to be OpenID-specific, its usage in this specification
    #: is actually referring to a general OAuth 2.0 feature that is not specific to OpenID Connect.
    op_policy_uri: str | None = pydantic.Field(
        default=None
    )

    #: URL that the authorization server provides to the person registering the client to
    #: read about the authorization server's terms of service. The registration process SHOULD
    #: display this URL to the person registering the client if it is given. As described in Section 5
    #: of :rfc:`8414`, despite the identifier ``op_tos_uri`` appearing to be OpenID-specific, its usage
    #: in this specification is actually referring to a general OAuth 2.0 feature that is not specific
    #: to OpenID Connect.
    op_tos_uri: str | None = pydantic.Field(
        default=None
    )

    #: URL of the authorization server's OAuth 2.0 revocation endpoint (:rfc:`7009`).
    revocation_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing a list of client authentication methods supported
    #: by this revocation endpoint (:rfc:`8414`). If omitted, the default is ``client_secret_basic``.
    revocation_endpoint_auth_methods_supported: list[ClientAuthenticationMethod] = pydantic.Field(
        default_factory=lambda: [ClientAuthenticationMethod.CLIENT_SECRET_BASIC]
    )

    #: JSON array containing a list of the JWS signing algorithms (``alg`` values) supported
    #: by the revocation endpoint for the signature on the JSON Web Token used to authenticate the
    #: client at the revocation endpoint for the ``private_key_jwt`` and ``client_secret_jwt`` authentication
    #: methods. This metadata entry MUST be present if either of these authentication methods are specified
    #: in the :attr:`revocation_endpoint_auth_methods_supported` entry. No default algorithms are implied if
    #: this entry is omitted. The value ``none`` MUST NOT be used.
    revocation_endpoint_auth_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: URL of the authorization server's OAuth 2.0 introspection endpoint (:rfc:`7662`).
    introspection_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing a list of client authentication methods supported
    #: by this introspection endpoint (:rfc:`8414`). If omitted, the default is ``client_secret_basic``.
    introspection_endpoint_auth_methods_supported: list[ClientAuthenticationMethod] = pydantic.Field(
        default_factory=lambda: [ClientAuthenticationMethod.CLIENT_SECRET_BASIC]
    )

    #: JSON array containing a list of the JWS signing algorithms (``alg`` values) supported
    #: by the introspection endpoint for the signature on the JSON Web Token (:rfc:`7519`) used to
    #: authenticate the client at the introspection endpoint for the ``private_key_jwt`` and
    #: ``client_secret_jwt`` authentication methods. This metadata entry MUST be present if either
    #: of these authentication methods are specified in the
    #: :attr:`introspection_endpoint_auth_methods_supported` entry. No default algorithms are implied
    #: if this entry is omitted. The value ``none`` MUST NOT be used.
    introspection_endpoint_auth_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of Proof Key for Code Exchange (PKCE) (:rfc:`7636`) code
    #: challenge methods supported by this authorization server. Code challenge method values are used
    #: in the ``code_challenge_method`` parameter defined in Section 4.3 of :rfc:`7636`. The valid code
    #: challenge method values are those registered in the `IANA PKCE Code Challenge Methods`_ registry.
    #: If omitted, the authorization server does not support PKCE.
    code_challenge_methods_supported: list[PKCEChallengeMethod] = pydantic.Field(
        default_factory=lambda: cast(list[PKCEChallengeMethod], [])
    )

    #: A JWT containing metadata values about the authorization server as claims. This is a string value
    #: consisting of the entire signed JWT. A ``signed_metadata`` metadata value SHOULD NOT appear as a
    #: claim in the JWT.
    signed_metadata: str | None = pydantic.Field(
        default=None
    )

    #: URL of the authorization server's device authorization endpoint, as
    #: defined in Section 3.1 of :rfc:`8628`.
    device_authorization_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: Boolean value indicating server support for mutual-TLS client
    #: certificate-bound access tokens. If omitted, the default value is ``False``.
    #: (:rfc:`8705`).
    tls_client_certificate_bound_access_tokens: bool = pydantic.Field(
        default=False
    )

    #: A JSON object containing alternative authorization server endpoints that,
    #: when present, an OAuth client intending to do mutual TLS uses in preference to the
    #: conventional endpoints (:rfc:`8705`). The parameter value itself consists of one or
    #: more endpoint parameters, such as ``token_endpoint``, ``revocation_endpoint``,
    #: ``introspection_endpoint``, etc., conventionally defined for the top level of
    #: authorization server metadata. An OAuth client intending to do mutual TLS (for
    #: OAuth client authentication and/or to acquire or use certificate-bound tokens) when
    #: making a request directly to the authorization server MUST use the alias URL of the
    #: endpoint within the ``mtls_endpoint_aliases``, when present, in preference to the endpoint
    #: URL of the same name at the top level of metadata. When an endpoint is not present in
    #: ``mtls_endpoint_aliases``, then the client uses the conventional endpoint URL defined at
    #: the top level of the authorization server metadata. Metadata parameters within ``mtls_endpoint_aliases``
    #: that do not define endpoints to which an OAuth client makes a direct request have no
    #: meaning and SHOULD be ignored.
    mtls_endpoint_aliases: dict[str, str] = pydantic.Field(
        default_factory=dict
    )

    #: The JSON array containing a list of the JWS signing algorithms supported by the server
    #: for signing the JWT used as NFV Token. See `ETSI GS NFV-SEC 022 V2.7.1`_.
    nfv_token_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (alg values) supported by the
    #: server to encode the JWT used as NFV Token. See `ETSI GS NFV-SEC 022 V2.7.1`_.
    nfv_token_encryption_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (enc values) supported by the
    #: server to encode the JWT used as NFV Token. See `ETSI GS NFV-SEC 022 V2.7.1`_.
    nfv_token_encryption_enc_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: URL of the OP's UserInfo Endpoint (`OpenID Core`_). This URL MUST use the
    #: https scheme and MAY contain port, path, and query parameter components.
    userinfo_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing a list of the Authentication Context Class References that
    #: this OP supports as defined in `OpenID Connect Discovery 1.0`_ (see also `OpenID Core`_).
    acr_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the Subject Identifier types that this OP
    #: supports. Valid types include pairwise and public (`OpenID Connect Discovery 1.0`_).
    subject_types_supported: list[SubjectIdentifier] = pydantic.Field(
        default_factory=lambda: cast(list[SubjectIdentifier], [])
    )

    #: JSON array containing a list of the JWS signing algorithms (``alg`` values)
    #: supported by the OP for the ID Token to encode the Claims in a JSON Web Token. The
    #: algorithm ``RS256`` MUST be included. The value ``none`` MAY be supported but MUST NOT
    #: be used unless the Response Type used returns no ID Token from the
    #: :attr:`authorization_endpoint` (such as when using the Authorization Code Flow)
    #: (`OpenID Connect Discovery 1.0`_).
    id_token_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (``alg`` values) supported
    #: by the OP for the ID Token to encode the Claims in a JSON Web Token (`OpenID Connect Discovery 1.0`_).
    id_token_encryption_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (``enc`` values) supported
    #: by the OP for the ID Token to encode the Claims in a JSON Web Token (`OpenID Connect Discovery 1.0`_).
    id_token_encryption_enc_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWS signing algorithms (``alg`` values) supported by
    #: the UserInfo Endpoint to encode the Claims in a JWT. The value ``none`` MAY be included (`OpenID
    #: Connect Discovery 1.0`_).
    userinfo_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (``alg`` values) supported
    #: by the UserInfo Endpoint to encode the Claims in a JWT (`OpenID Connect Discovery 1.0`_).
    userinfo_encryption_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (``enc`` values) supported
    #: by the UserInfo Endpoint to encode the Claims in a JWT (`OpenID Connect Discovery 1.0`_).
    userinfo_encryption_enc_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWS signing algorithms (``alg`` values) supported
    #: by the OP for Request Objects, which are described in Section 6.1 of `OpenID Connect Core 1.0`_.
    #: These algorithms are used both when the Request Object is passed by value (using the ``request``
    #: parameter) and when it is passed by reference (using the ``request_uri`` parameter). Servers
    #: SHOULD support ``none`` and ``RS256`` (`OpenID Connect Discovery 1.0`_).
    request_object_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (``alg`` values) supported
    #: by the OP for Request Objects. These algorithms are used both when the Request Object is passed
    #: by value and when it is passed by reference (`OpenID Connect Discovery 1.0`_).
    request_object_encryption_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE encryption algorithms (``enc`` values) supported
    #: by the OP for Request Objects. These algorithms are used both when the Request Object is passed by
    #: value and when it is passed by reference (`OpenID Connect Discovery 1.0`_).
    request_object_encryption_enc_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the ``display`` parameter values that the OpenID Provider
    #: supports. These values are described in Section 3.1.2.1 of `OpenID Connect Core 1.0`_ (`OpenID
    #: Connect Discovery 1.0`_).
    display_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the Claim Types that the OpenID Provider supports. These Claim
    #: Types are described in Section 5.6 of `OpenID Connect Core 1.0`_. Values defined by `OpenID Connect Discovery
    #: 1.0`_ are ``normal``, ``aggregated``, and ``distributed``. If omitted, the implementation supports only
    #: ``normal`` Claims (`OpenID Connect Discovery 1.0`_).
    claim_types_supported: list[str] = pydantic.Field(
        default_factory=lambda: ['normal']
    )

    #: JSON array containing a list of the Claim Names of the Claims that the OpenID Provider MAY be
    #: able to supply values for. Note that for privacy or other reasons, this might not be an exhaustive
    #: list (`OpenID Connect Discovery 1.0`_).
    claims_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: Languages and scripts supported for values in Claims being returned, represented as a JSON array of
    #: BCP47 (:rfc:`5646`) language tag values. Not all languages and scripts are necessarily supported for all
    #: Claim values (`OpenID Connect Discovery 1.0`_).
    claims_locales_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: Boolean value specifying whether the OP supports use of the claims parameter, with ``True`` indicating support.
    #: If omitted, the default value is ``False`` (`OpenID Connect Discovery 1.0`_).
    claims_parameter_supported: bool = pydantic.Field(
        default=False
    )

    #: Boolean value specifying whether the OP supports use of the request parameter, with ``True`` indicating
    #: support. If omitted, the default value is ``False`` (`OpenID Connect Discovery 1.0`_).
    request_parameter_supported: bool = pydantic.Field(
        default=False
    )

    #: Boolean value specifying whether the OP supports use of the ``request_uri`` parameter, with ``True``
    #: indicating support. If omitted, the default value is ``True`` if the authorization server is an OpenID
    #: server (`OpenID Connect Discovery 1.0`_).
    request_uri_parameter_supported: bool = pydantic.Field(
        default=False
    )

    #: Boolean value specifying whether the OP requires any ``request_uri`` values used to be pre-registered
    #: using the request_uris registration parameter. Pre-registration is REQUIRED when the value is ``True``. If omitted,
    #: the default value is ``False`` (`OpenID Connect Discovery 1.0`_).
    require_request_uri_registration: bool = pydantic.Field(
        default=False
    )

    #: Indicates where authorization request needs to be protected as Request Object and provided through either
    #: ``request`` or ``request_uri`` parameter (:rfc:`9101`).
    require_signed_request_object: bool = pydantic.Field(
        default=False
    )

    #: The URL of the pushed authorization request endpoint at which a client can post an authorization request to
    #: exchange for a request_uri value usable at the authorization server (:rfc:`9126`).
    pushed_authorization_request_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: Boolean parameter indicating whether the authorization server accepts authorization request data only
    #: via PAR. If omitted, the default value is ``false`` (:rfc:`9126`).
    require_pushed_authorization_requests: bool = pydantic.Field(
        default=False
    )

    #: JSON array containing a list of the :rfc:`7515` signing algorithms (``alg`` values), as
    #: defined in :rfc:`7518`, supported by the introspection endpoint to sign the response (:rfc:`9701`).
    introspection_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE (:rfc:`7516`) encryption algorithms (``alg`` values),
    #: as defined in JWA (:rfc:`7518`), supported by the introspection endpoint to encrypt the content
    #: encryption key for introspection responses (content key encryption) (:rfc:`9701`).
    introspection_encryption_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: JSON array containing a list of the JWE :rfc:`7516` encryption algorithms (``enc`` values), as
    #: defined in JWA :rfc:`7518`, supported by the introspection endpoint to encrypt the response (content
    #: encryption) (:rfc:`9701`).
    introspection_encryption_enc_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: Boolean parameter indicating whether the authorization server provides the ``iss`` parameter in the
    #: authorization response as defined in Section 2 of :rfc:`9207`. If omitted, the default value is ``False``.
    authorization_response_iss_parameter_supported: bool = pydantic.Field(
        default=False
    )

    #: URL of an OP iframe that supports cross-origin communications for session state information with
    #: the RP Client, using the HTML5 postMessage API. This URL MUST use the https scheme and MAY contain port,
    #: path, and query parameter components. The page is loaded from an invisible iframe embedded in an RP page so
    #: that it can run in the OP's security context. It accepts postMessage requests from the relevant RP iframe
    #: and uses postMessage to post back the login status of the End-User at the OP (`OpenID Connect Session
    #: Management 1.0`_).
    check_session_iframe: str | None = pydantic.Field(
        default=None
    )

    #: Boolean value specifying whether the OP supports HTTP-based logout, with ``True`` indicating support.
    #: If omitted, the default value is ``False`` (`OpenID Connect Front-Channel Logout 1.0`_).
    frontchannel_logout_supported: bool = pydantic.Field(
        default=False
    )

    #: Boolean value specifying whether the OP supports back-channel logout, with ``True`` indicating support.
    #: If omitted, the default value is ``False`` (`OpenID Connect Back-Channel Logout 1.0`_).
    backchannel_logout_supported: bool = pydantic.Field(
        default=False
    )

    #: Boolean value specifying whether the OP can pass a sid (session ID) Claim in the Logout Token to identify
    #: the RP session with the OP. If supported, the sid Claim is also included in ID Tokens issued by the OP. If omitted,
    #: the default value is ``False`` (`OpenID Connect Back-Channel Logout 1.0`_).
    backchannel_logout_session_supported: bool = pydantic.Field(
        default=False
    )

    #: URL at the OP to which an RP can perform a redirect to request that the End-User be logged out at the OP.
    #: This URL MUST use the https scheme and MAY contain port, path, and query parameter components (`OpenID Connect
    #: RP-Initiated Logout 1.0`_).
    end_session_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing one or more of ``poll``, ``ping``, and ``push``
    #: (`OpenID Connect Client-Initiated Backchannel Authentication Flow - Core 1.0`_).
    backchannel_token_delivery_modes_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: URL of the OP's Backchannel Authentication Endpoint as defined in Section 7
    #: of `OpenID Connect Client-Initiated Backchannel Authentication Flow - Core 1.0`_.
    backchannel_authentication_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing a list of the JWS signing algorithms (alg values) supported by the OP
    #: for signed authentication requests, which are described in Section 7.1.1 of `OpenID Connect Client-Initiated Backchannel
    #: Authentication Flow - Core 1.0`_. If omitted, signed authentication requests are
    #: not supported by the OP.
    backchannel_authentication_request_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: Boolean value specifying whether the OP supports the use of the ``user_code`` parameter,
    #: with ``True`` indicating support. If omitted, the default value is ``False`` `OpenID Connect
    #: Client-Initiated Backchannel Authentication Flow - Core 1.0`_.
    backchannel_user_code_parameter_supported: bool = pydantic.Field(
        default=False
    )

    #: JSON array containing the authorization details types the authorization server supports
    #: (:rfc:`9396`).
    authorization_details_types_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: A JSON array containing a list of the JWS ``alg`` values supported by the authorization
    #: server for DPoP proof JWTs (:rfc:`9449`).
    dpop_signing_alg_values_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    #: Federation Registration Endpoint (`OpenID Federation 1.0`_).
    federation_registration_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: URL referencing a signed JWT having this authorization server's JWK
    #: Set document as its payload (`OpenID Federation 1.0`_).
    signed_jwks_uri: str | None = pydantic.Field(
        default=None
    )

    #: JSON Web Key Set document, passed by value (`OpenID Federation 1.0`_).
    jwks: dict[str, Any] | None = pydantic.Field(
        default=None
    )

    #: Human-readable name representing the organization owning this authorization
    #: server (`OpenID Federation 1.0`_).
    organization_name: str | None = pydantic.Field(
        default=None
    )

    #: Human-readable name of the authorization server to be presented to
    #: the End-User (`OpenID Federation 1.0`_).
    display_name: str | None = pydantic.Field(
        default=None
    )

    #: Human-readable brief description of this authorization server presentable
    #: to the End-User (`OpenID Federation 1.0`_).
    description: str | None = pydantic.Field(
        default=None
    )

    #: JSON array with one or more strings representing search keywords, tags,
    #: categories, or labels that apply to this authorization server (`OpenID Federation 1.0`_).
    keywords: list[str] = pydantic.Field(
        default_factory=list
    )

    #: Array of strings representing ways to contact people responsible for this
    #: authorization server, typically email addresses (`OpenID Federation 1.0`_).
    contacts: list[str] = pydantic.Field(
        default_factory=list
    )

    #: URL that references a logo for the organization owning this authorization
    #: server (`OpenID Federation 1.0`_).
    logo_uri: str | None = pydantic.Field(
        default=None
    )

    #: URL for documentation of additional information about this authorization
    #: server viewable by the End-User (`OpenID Federation 1.0`_).
    information_uri: str | None = pydantic.Field(
        default=None
    )

    #: URL of a Web page for the organization owning this authorization
    #: server (`OpenID Federation 1.0`_).
    organization_uri: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing a list of resource identifiers for OAuth protected resources that can
    #: be used with this authorization server. Authorization servers MAY choose not to advertise
    #: some supported protected resources even when this parameter is used. In some use cases, the
    #: set of protected resources will not be enumerable, in which case this metadata parameter
    #: will not be present (:rfc:`9728`).
    protected_resources: list[str] = pydantic.Field(
        default_factory=list
    )

    #: URL of the Authorization Server aggregating OAuth Token Status List URLs for
    #: token status management (`Token Status List`_).
    status_list_aggregation_endpoint: str | None = pydantic.Field(
        default=None
    )

    #: JSON array containing a list of Token Types that can be requested as a ``requested_token_type``
    #: in the Token Exchange request when performing Identity and Authorization Chaining Across
    #: Domains. In situations where it might be an information disclosure concern, authorization
    #: servers MAY choose not to advertise some supported requested token types even when this parameter
    #: is used, and lack of a value does not necessarily mean that the token type is
    #: unsupported (:rfc:`10092`).
    identity_chaining_requested_token_types_supported: list[str] = pydantic.Field(
        default_factory=list
    )

    _discovered: bool = pydantic.PrivateAttr(
        default=False
    )


    @property
    def metadata_urls(self) -> list[str]:
        """A :class:`list` of strings containing the possible metadata URL for
        the specified :attr:`issuer`.
        """
        args = urllib.parse.urlsplit(self.issuer)
        path = args.path.rstrip('/')
        return list([
            urllib.parse.urlunsplit((
                args.scheme,
                args.netloc,
                f'/.well-known/oauth-authorization-server{path}',
                '',
                '',
            )),
            urllib.parse.urlunsplit((
                args.scheme,
                args.netloc,
                f'{path}/.well-known/openid-configuration',
                '',
                '',
            )),
        ])

    @pydantic.model_validator(mode='after')
    def _validate_issuer(self, info: pydantic.ValidationInfo):
        if info.context:
            if (iss := info.context.get('issuer')) and self.issuer != iss:
                raise IssuerMismatch(
                    'The "issuer" in metadata MUST match the requested issuer URL.',
                    expected=iss,
                    actual=self.issuer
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
    def _(self, _: TokenExchangeRequestParameters) -> str:
        if self.token_endpoint is None:
            raise ValueError('The token endpoint URL is not known.')
        return self.token_endpoint

    def is_discovered(self) -> bool:
        """Return a boolean indicating if the :class:`AuthorizationServerMetadata`
        is discovered from the authorization servers' metadata endpoint."""
        return self._discovered