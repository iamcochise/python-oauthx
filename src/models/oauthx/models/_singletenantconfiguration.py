from typing import Any

import pydantic

from oauthx.types import DomainNameField
from ._client import Client
from ._realm import Realm
from ._realmissuer import RealmIssuer
from ._tenantconfiguration import TenantConfiguration


class SingleTenantConfiguration(TenantConfiguration):
    """Like :class:`TenantConfiguration`, but for single-tenant
    deployments.

    The implicit assumption of :class:`SingleTenantConfiguration` that it
    is instantiated as code (possibly via configuration files). This means
    that :term:`Realms <Realm>` and :term:`Issuers <Issuer>` cannot be
    dynamically created.
    """
    __module__: str = 'oauthx.models'
    model_config = {'frozen': True}

    hostname: DomainNameField = pydantic.Field(
        default=...
    )

    clients: list[Client] = pydantic.Field(
        default_factory=lambda: []
    )

    issuers: list[RealmIssuer] = pydantic.Field(
        default_factory=lambda: []
    )

    _clients: dict[str, Client] = pydantic.PrivateAttr(
        default_factory=dict
    )

    _realm: Realm | None = pydantic.PrivateAttr(
        default=None
    )

    @property
    def realm(self) -> Realm:
        assert self._realm
        return self._realm

    def model_post_init(self, context: Any) -> None:
        self._realm = Realm(hostname=self.hostname)
        for issuer in self.issuers:
            issuer.add_to_realm(self.realm)
        for client in self.clients:
            self._clients[client.client_id] = client

    def get_client(self, client_id: str) -> Client | None:
        return self._clients.get(client_id)