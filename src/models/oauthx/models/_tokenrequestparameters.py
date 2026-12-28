from typing import get_args
from typing import get_origin
from typing import Any
from typing import Generic
from typing import Literal
from typing import TypeVar
from typing import TYPE_CHECKING

import pydantic
import pydantic_core

from oauthx.types import ClientIdentificationMethod
from ._requestparameters import RequestParameters
if TYPE_CHECKING:
    from oauthx.bases import AbstractAuthorizationBackend
    from ._requestcontext import RequestContext

G = TypeVar('G')


class TokenRequestParameters(RequestParameters, Generic[G]):
    __module__: str = 'oauthx.models'

    client_id: str | None = pydantic.Field(
        default=None
    )

    client_secret: pydantic.SecretStr | None = pydantic.Field(
        default=None
    )

    client_assertion_type: str | None = pydantic.Field(
        default=None
    )

    client_assertion: str | None = pydantic.Field(
        default=None
    )

    authorization_details: str | None = pydantic.Field(
        default=None
    )

    #: **REQUIRED.** Specifies the kind of grant that is requested by the
    #: client.
    grant_type: G = pydantic.Field(
        default=...
    )

    @classmethod
    def __pydantic_init_subclass__(cls, **kwargs: Any) -> None:
        super().__pydantic_init_subclass__(**kwargs)
        field = cls.model_fields.get('grant_type')
        if field is not None and get_origin(field.annotation) is Literal:
            args = get_args(field.annotation)
            if len(args) == 1:
                field.default = args[0]
                cls.model_rebuild(force=True)

    @pydantic.model_validator(mode='after')
    def _validate_client_secret(self):
        if self.client_secret is not None and not self.client_id:
            raise pydantic_core.PydanticCustomError(
                'oauth_invalid_request',
                'The "client_id" parameter is required.'
            )
        return self

    @pydantic.model_validator(mode='after')
    def _validate_client_assertion(self):
        if not (bool(self.client_assertion_type) == bool(self.client_assertion)):
            raise pydantic_core.PydanticCustomError(
                'oauth_invalid_request',
                'The "client_assertion_type" and "client_assertion" parameters '
                'MUST be used together.'
            )
        return self

    @pydantic.model_validator(mode='after')
    def _validate_auth_method(self):
        if self.client_secret\
        and bool(self.client_assertion_type or self.client_assertion):
            raise pydantic_core.PydanticCustomError(
                'oauth_invalid_request',
                'Authentication methods "client_secret_post" and "client_secret_jwt" '
                 'or "private_key_jwt" must not be mixed.'
            )
        return self

    def get_client_id(
        self,
        backend: 'AbstractAuthorizationBackend[Any]',
        context: 'RequestContext'
    ) -> tuple[str | None, ClientIdentificationMethod]:
        if self.is_client_assertion():
            raise NotImplementedError('Client assertions are not implemented.')
        client_id, method = self.client_id, ClientIdentificationMethod.NONE
        if client_id is not None:
            method = ClientIdentificationMethod.PARAMS
        return client_id, method

    def is_authenticating(self) -> bool:
        """Return ``True`` if the client provided authentication credentials."""
        return self.is_client_assertion() or self.is_client_secret()

    def is_client_assertion(self) -> bool:
        """Return ``True`` if the client authenticates using a JWT assertion."""
        return self.client_assertion is not None

    def is_client_secret(self) -> bool:
        """Return ``True`` if the client authenticates using a client
        secret.
        """
        return self.client_secret is not None