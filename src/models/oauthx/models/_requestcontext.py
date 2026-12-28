import functools
import logging
import secrets
from typing import Any
from typing import ClassVar
from typing import TYPE_CHECKING

import pydantic

from oauthx.types import AuthorizationServerEndpointType
from oauthx.types import ClientAuthenticationMethod
from oauthx.types import ClientIdentificationMethod
from oauthx.types import OAuthException
from ._abstractclient import AbstractClient
from ._nullclient import NullClient
from ._realm import Realm
if TYPE_CHECKING:
    from ._requestparameters import RequestParameters


class RequestContext(pydantic.BaseModel):
    """Maintains state during the lifecycle of a single OAuth 2.x
    request.
    """
    __module__: str = 'oauthx.models'
    HTTP_HEADER_AUTHORIZATION: ClassVar[str]       = 'authorization'
    HTTP_HEADER_JWT_ATTESTATION: ClassVar[str]     = 'oauth-client-attestation'
    HTTP_HEADER_JWT_ATTESTATION_POP: ClassVar[str] = 'oauth-client-attestation-pop'
    logger: ClassVar[logging.Logger] = logging.getLogger('uvicorn') # TODO: Setup logging

    # Identifies this specific request.
    request_id: str = pydantic.Field(
        default_factory=lambda: secrets.token_urlsafe(32)
    )

    #: Indicates the standard endpoint to which a request is being made.
    endpoint: AuthorizationServerEndpointType = pydantic.Field(
        default=...
    )

    #: The HTTP method that the client used to make the request.
    http_method: str = pydantic.Field(
        default=...
    )

    #: The HTTP headers that the caller included in the request.
    http_headers: dict[str, str] = pydantic.Field(
        default=...
    )

    #: Identifies the currrent :term:`Realm`.
    realm_id: str | None = pydantic.Field(
        default=None
    )

    #: The ``client_id`` of the current client, based on the request headers
    #: or parameters. Does not mean that the client succesfully authenticated.
    client_id: str | None = pydantic.Field(
        default=None
    )

    #: The current client. Note that this does not mean an *authenticated*
    #: client.
    client: AbstractClient = pydantic.Field(
        default_factory=NullClient
    )

    #: The method that the client used to identitfy itself. It defaults
    #: to :attr:`~oauthx.types.ClientIdentificationMethod.NONE`, meaning
    #: that the client is not identified.
    client_ident_method: ClientIdentificationMethod = pydantic.Field(
        default=ClientIdentificationMethod.NONE
    )

    #: The method that the client used to authenticate. It defaults
    #: to :attr:`~oauthx.types.ClientAuthenticationMethod.NONE`.
    client_auth_method: ClientAuthenticationMethod = pydantic.Field(
        default=ClientAuthenticationMethod.NONE
    )

    #: The current :term:`Realm` represented as a :class:`Realm` instance.
    realm: Realm | None = pydantic.Field(
        default=None
    )

    #: A valid, trusted and allowed redirect URI.
    redirect_uri: str | None = pydantic.Field(
        default=None
    )

    @functools.cached_property
    def host(self) -> str:
        host = self.http_headers.get('host')\
            or self.http_headers.get('Host', '')
        if not host:
            raise OAuthException(
                error='invalid_request',
                description='An HTTP request must include a non-empty Host header.',
                status_code=400
            )
        return host.lower().strip()

    @pydantic.field_validator('http_headers', mode='after')
    def _validate_headers(cls, headers: dict[str, str]) -> dict[str, str]:
        headers = {str.lower(k): v for k, v in headers.items()}
        supplied = set(headers.keys())
        if supplied & {cls.HTTP_HEADER_JWT_ATTESTATION, cls.HTTP_HEADER_JWT_ATTESTATION_POP}:
            if cls.HTTP_HEADER_JWT_ATTESTATION not in supplied:
                raise OAuthException(
                    error='invalid_request',
                    description='The Oauth-Client-Attestation header is required.',
                    status_code=400
                )
            if cls.HTTP_HEADER_JWT_ATTESTATION_POP not in supplied:
                raise OAuthException(
                    error='invalid_request',
                    description='The Oauth-Client-Attestation-PoP header is required.',
                    status_code=400
                )
            if cls.HTTP_HEADER_AUTHORIZATION in supplied\
            and headers[cls.HTTP_HEADER_AUTHORIZATION].lower().startswith('basic '):
                raise OAuthException(
                    error='invalid_request',
                    description=(
                        'The Authorization header must not be combined with '
                        'OAuth 2.0 Attestation-Based Client Authentication.'
                    ),
                    status_code=400
                )
        return headers

    def model_post_init(self, context: Any) -> None:
        # At this point we know that either Basic, Attestation or no
        # authentication is used. Note that this does not check the
        # request parameters; so if client_auth_method is not "none",
        # then the parameters may not specify an authentication method.
        if self.HTTP_HEADER_AUTHORIZATION in self.http_headers:
            self.client_auth_method = ClientAuthenticationMethod.CLIENT_SECRET_BASIC
        elif self.HTTP_HEADER_JWT_ATTESTATION in self.http_headers\
        and self.http_headers[self.HTTP_HEADER_AUTHORIZATION].lower().startswith('basic '):
            self.client_auth_method = ClientAuthenticationMethod.ATTESTED_JWT_CLIENT_AUTH

    def can_client_authenticate(self) -> bool:
        """Return a boolean indicating if client authentication is supported in
        this context.
        """
        return self.endpoint.can_client_authenticate()

    def get_header(self, name: str) -> str | None:
        return self.http_headers.get(str.lower(name))

    def has_parameters(self) -> bool:
        """Return a boolean indicating if the endpoint that received this context
        accepts parameters.
        """
        return self.endpoint.has_parameters()

    def is_authenticated(self) -> bool:
        """Return a boolean indicating if the client is authenticated."""
        return self.client_auth_method != ClientAuthenticationMethod.NONE

    def is_authenticating(self, params: 'RequestParameters') -> bool:
        """Return a bool indicating if the client wants to authenticate."""
        return params.is_authenticating()\
            or str.startswith(self.http_headers.get('Authorization', '').lower(), 'basic ')\
            or bool(self.http_headers.keys() & {'OAuth-Client-Attestation-PoP', 'OAuth-Client-Attestation'})

    def is_valid(self) -> bool:
        """Return a bool indicating if the context is valid. Always returns ``False``."""
        return False

    def log(self, level: int, msg: str, *args: Any) -> None:
        self.logger.log(level, msg, *args, extra={'request_id': self.request_id})