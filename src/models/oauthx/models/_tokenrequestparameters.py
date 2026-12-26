from typing import get_args
from typing import get_origin
from typing import Any
from typing import Generic
from typing import Literal
from typing import TypeVar

import pydantic

from ._requestparameters import RequestParameters


G = TypeVar('G')


class TokenRequestParameters(RequestParameters, Generic[G]):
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