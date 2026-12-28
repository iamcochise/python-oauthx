import pydantic

from ._issuer import Issuer
from ._realm import Realm


class RealmIssuer(Issuer):
    """A (sub) :term:`Issuer` in a specific :term:`Realm`."""
    __module__: str = 'oauthx.models'

    realm_id: str = pydantic.Field(
        default=...,
        exclude=True
    )

    name: str = pydantic.Field(
        default=...,
        pattern=r'^[a-z0-9-]+$'
    )

    _realm: Realm | None = pydantic.PrivateAttr(
        default=None
    )

    @property
    def realm(self):
        assert self._realm
        return self._realm

    @pydantic.computed_field(return_type=str)
    @property
    def domain(self) -> str:
        return self.realm.hostname

    def add_to_realm(self, realm: Realm):
        self._realm = realm

    def get_issuer_identifier(self) -> str:
        return f'{self.realm.issuer_id}/{self.name}'