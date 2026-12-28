from typing import cast

import pydantic

from oauthx.types import DomainNameField
from oauthx.types import IssuerField
from oauthx.types import ClientAuthenticationMethod
from oauthx.types import GrantTypeEnum
from ._abstractclient import AbstractClient
from ._abstractclientcredential import AbstractClientCredential
from ._plaintextclientsecret import PlainTextClientSecret


class Client(AbstractClient):
    """Represents an OAuth 2.0 (:rfc:`6749`) Client."""
    #: Identifies the :class:`Realm` to which this client belongs.
    realm_id: DomainNameField = pydantic.Field(
        default=...
    )

    #: The issuer identifier of the authorization server. Its value MUST be a
    #: URL that uses the ``https`` scheme without any query or fragment components
    #: (based on :rfc:`9207`).
    issuer_id: IssuerField = pydantic.Field(
        default=...
    )

    #: OAuth 2.0 client identifier string. It MUST NOT (deviation from SHOULD NOT)
    #: be currently valid for any other registered client, though an authorization
    #: server MAY issue the same client identifier to multiple instances of a
    #: registered client at its discretion (:rfc:`7591`).
    client_id: str = pydantic.Field(
        default=...,
        min_length=1,
    )

    #: Human-readable string name of the client to be presented to the end-user during authorization.
    #: If omitted, the authorization server MAY display the raw "client_id" value to the end-user
    #: instead (:rfc:`7591`).
    client_name: str | None = pydantic.Field(
        default=None
    )

    #: Indicates if the client is confidential (authentication is required).
    confidential: bool = pydantic.Field(
        default=True
    )

    #: The set of client credentials.
    credentials: set[PlainTextClientSecret] = pydantic.Field(
        default_factory=lambda: set()
    )

    #: String indicator of the requested authentication method for the token endpoint.
    #: See [`IANA-OAUTH`_].
    token_endpoint_auth_method: ClientAuthenticationMethod = pydantic.Field(
        default=ClientAuthenticationMethod.CLIENT_SECRET_BASIC
    )

    #: Array of OAuth 2.0 grant type strings that the client can use at the token
    #: endpoint (:rfc:`7591`).
    grant_types: list[GrantTypeEnum] = pydantic.Field(
        default_factory=lambda: []
    )

    @pydantic.model_validator(mode='after')
    def _validate_confidential(self):
        if self.is_confidential():
            if self.token_endpoint_auth_method == ClientAuthenticationMethod.NONE:
                raise ValueError(
                    'Token endpoint authentication method cannot be "none" for '
                    'confidential clients.'
                )
            if not self.credentials:
                raise ValueError(
                    'A confidential client must specify at least one credential.'
                )
        else:
            if self.token_endpoint_auth_method != ClientAuthenticationMethod.NONE:
                raise ValueError(
                    'A public client must specify the "none" token endpoint authentication '
                    'method'
                )

        return self

    def allows_auth_method(self, method: ClientAuthenticationMethod) -> bool:
        """Return a boolean indicating if the client allows the
        given authentication method.
        """
        return self.token_endpoint_auth_method == method

    def available_credentials(self) -> set[AbstractClientCredential]:
        return cast(set[AbstractClientCredential], self.credentials)

    def is_confidential(self) -> bool:
        return self.confidential

    def is_identified(self) -> bool:
        return True

    def in_realm(self, realm_id: str) -> bool:
        return realm_id == self.realm_id

    def must_authenticate(self) -> bool:
        return self.token_endpoint_auth_method != ClientAuthenticationMethod.NONE