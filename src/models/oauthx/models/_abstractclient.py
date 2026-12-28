import pydantic

from oauthx.types import ClientAuthenticationMethod
from ._abstractclientcredential import AbstractClientCredential


class AbstractClient(pydantic.BaseModel):
    __module__: str = 'oauthx.models'

    def allows_auth_method(self, method: ClientAuthenticationMethod) -> bool:
        """Return a boolean indicating if the client allows the
        given authentication method.
        """
        return False

    def available_credentials(self) -> set[AbstractClientCredential]:
        """Return the set of credentials that are available for authentication."""
        raise NotImplementedError

    def can_authenticate_using(self, method: ClientAuthenticationMethod) -> bool:
        """Return a boolean indicating if the client can authenticate using
        the given `method` i.e. the client *allows* the method and has
        credentials that *support* the method.
        """
        return self.allows_auth_method(method) and self.has_credential(method)

    def has_credential(self, method: ClientAuthenticationMethod) -> bool:
        """Return a boolean indicating if the client has any credential
        that supports the given method.
        """
        return any(c.supports(method) for c in self.available_credentials())

    def in_realm(self, realm_id: str) -> bool:
        """Return a boolean indicating if the client is in the given
        realm `realm_id`.
        """
        return False

    def is_authenticated(self) -> bool:
        return False

    def is_confidential(self) -> bool:
        return True

    def is_identified(self) -> bool:
        return False

    def is_public(self) -> bool:
        return not self.is_confidential()

    def must_authenticate(self) -> bool:
        return True