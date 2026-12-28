import enum


class AuthorizationServerEndpointType(enum.StrEnum):
    """Enumeration of standard OAuth 2.x and OpenID Connect endpoint types."""
    __module__: str = 'oauthx.types'

    # Core OAuth 2.0 (RFC 6749)
    AUTHORIZATION         = 'authorization'
    TOKEN                 = 'token'

    # Extensions/client management.
    REVOCATION            = 'revocation' # RFC 7009
    INTROSPECTION         = 'introspection' # RFC 7662
    REGISTRATION          = 'registration' # RFC 7591 (Dynamic Client Registration)

    # Advanced / Security (RFC 9126, RFC 8628, CIBA)
    DEVICE_AUTHORIZATION  = 'device_authorization' # RFC 8628
    PAR                   = 'pushed_authorization_request' # RFC 9126
    CIBA                  = 'backchannel_authentication' # OIDC CIBA

    # OpenID Connect (OIDC Core 1.0 / Discovery 1.0)
    USERINFO              = 'userinfo'
    JWKS                  = 'jwks'
    END_SESSION           = 'end_session'

    # Discovery
    METADATA                = 'metadata'
    FEDERATION_REGISTRATION = 'federation_registration'

    def can_client_authenticate(self) -> bool:
        """Return a boolean indicating if the client can authenticate with
        this endpoint.
        """
        return self not in {
            AuthorizationServerEndpointType.AUTHORIZATION,
            AuthorizationServerEndpointType.END_SESSION,
            AuthorizationServerEndpointType.JWKS,
            AuthorizationServerEndpointType.METADATA,
            AuthorizationServerEndpointType.USERINFO
        }

    def has_parameters(self):
        """Return a boolean indicating if the endpoint accepts parameters."""
        return self in {
            AuthorizationServerEndpointType.AUTHORIZATION,
            AuthorizationServerEndpointType.TOKEN
        }