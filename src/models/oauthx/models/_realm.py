from typing import TYPE_CHECKING

import pydantic

from oauthx.types import DomainNameField
from ._issuer import Issuer
if TYPE_CHECKING:
    from ._requestcontext import RequestContext


class Realm(Issuer):
    """Defines a logical security boundary within a specific :class:`Tenant`."""
    __module__: str = 'oauthx.models'

    hostname: DomainNameField = pydantic.Field(
        default=...
    )

    def add_to_context(self, context: 'RequestContext') -> None:
        if context.realm_id != self.hostname:
            raise ValueError('Identified Realm must match hostname.')
        context.realm = self

    def get_issuer_identifier(self) -> str:
        return f'https://{self.hostname}'