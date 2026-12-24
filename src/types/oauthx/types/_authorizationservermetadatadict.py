from typing import Any
from typing import TypedDict

from ._granttypeenum import GrantTypeEnum
from ._proprietarygranttype import ProprietaryGrantType


class AuthorizationServerMetadataDict(TypedDict, total=False):
    """A :class:`TypedDict` implementation that contains the members from
    the Authorization Server Metadata document, as specified in :rfc:`8414`,
    excluding ``issuer``.
    """
    authorization_endpoint: str | None
    token_endpoint: str | None
    jwks_uri: str | None
    registration_endpoint: str | None
    scopes_supported: list[str]
    response_types_supported: list[str]
    response_modes_supported: list[str]
    grant_types_supported: list[GrantTypeEnum | ProprietaryGrantType | str]
    token_endpoint_auth_methods_supported: list[str]
    token_endpoint_auth_signing_alg_values_supported: list[str]
    service_documentation: str | None
    ui_locales_supported: list[str]
    op_policy_uri: str | None
    op_tos_uri: str | None
    revocation_endpoint: str | None
    revocation_endpoint_auth_methods_supported: list[str]
    revocation_endpoint_auth_signing_alg_values_supported: list[str]
    introspection_endpoint: str | None
    introspection_endpoint_auth_methods_supported: list[str]
    introspection_endpoint_auth_signing_alg_values_supported: list[str]
    code_challenge_methods_supported: list[str]
    signed_metadata: str | None
    device_authorization_endpoint: str | None
    tls_client_certificate_bound_access_tokens: bool
    mtls_endpoint_aliases: dict[str, str]
    nfv_token_signing_alg_values_supported: list[str]
    nfv_token_encryption_alg_values_supported: list[str]
    nfv_token_encryption_enc_values_supported: list[str]
    userinfo_endpoint: str | None
    acr_values_supported: list[str]
    subject_types_supported: list[str]
    id_token_signing_alg_values_supported: list[str]
    id_token_encryption_alg_values_supported: list[str]
    id_token_encryption_enc_values_supported: list[str]
    userinfo_signing_alg_values_supported: list[str]
    userinfo_encryption_alg_values_supported: list[str]
    userinfo_encryption_enc_values_supported: list[str]
    request_object_signing_alg_values_supported: list[str]
    request_object_encryption_alg_values_supported: list[str]
    request_object_encryption_enc_values_supported: list[str]
    display_values_supported: list[str]
    claim_types_supported: list[str]
    claims_supported: list[str]
    claims_locales_supported: list[str]
    claims_parameter_supported: bool
    request_parameter_supported: bool
    request_uri_parameter_supported: bool
    require_request_uri_registration: bool
    require_signed_request_object: bool
    pushed_authorization_request_endpoint: str | None
    require_pushed_authorization_requests: bool
    introspection_signing_alg_values_supported: list[str]
    introspection_encryption_alg_values_supported: list[str]
    introspection_encryption_enc_values_supported: list[str]
    authorization_response_iss_parameter_supported: bool
    check_session_iframe: str | None
    frontchannel_logout_supported: bool
    backchannel_logout_supported: bool
    backchannel_logout_session_supported: bool
    end_session_endpoint: str | None
    backchannel_token_delivery_modes_supported: list[str]
    backchannel_authentication_endpoint: str | None
    backchannel_authentication_request_signing_alg_values_supported: list[str]
    backchannel_user_code_parameter_supported: bool
    authorization_details_types_supported: list[str]
    dpop_signing_alg_values_supported: list[str]
    federation_registration_endpoint: str | None
    signed_jwks_uri: str | None
    jwks: dict[str, Any] | None
    organization_name: str | None
    display_name: str | None
    description: str | None
    keywords: list[str]
    contacts: list[str]
    logo_uri: str | None
    information_uri: str | None
    organization_uri: str | None
    protected_resources: list[str]
    status_list_aggregation_endpoint: str | None
    identity_chaining_requested_token_types_supported: list[str]