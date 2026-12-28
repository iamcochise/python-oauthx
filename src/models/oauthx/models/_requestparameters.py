import functools
from typing import get_args
from typing import get_origin
from typing import Any
from typing import ClassVar
from typing import NoReturn
from typing import Self
from typing import Union
from types import UnionType
from typing import TYPE_CHECKING

import pydantic
from urllib.parse import parse_qs
from urllib.parse import urlencode

from oauthx.types import ClientAuthenticationMethod
from oauthx.types import ClientIdentificationMethod
from oauthx.types import Encoding
from oauthx.types import OAuthException
if TYPE_CHECKING:
    from oauthx.bases import AbstractAuthorizationBackend
    from ._requestcontext import RequestContext


class RequestParameters(pydantic.BaseModel):
    """The base class for all Open Authorization 2.x requests."""
    model_config = {'extra': 'ignore'}
    __module__: str = 'oauthx.models'

    # Specifies the default encoding.
    __encoding__: ClassVar[Encoding]

    _url: str | None = pydantic.PrivateAttr(
        default=None
    )

    @staticmethod
    def _is_sequence_annotation(annotation: Any) -> bool:
        origin = get_origin(annotation)
        if origin in (list, set, frozenset, tuple):
            return True
        if origin in (Union, UnionType):
            return any(RequestParameters._is_sequence_annotation(a) for a in get_args(annotation))
        return False

    @classmethod
    def model_validate_form(cls, formdata: bytes | str) -> Self:
        """Create a new instance from a string or byte-sequences holding
        ``application/x-www-form-urlencoded`` OAuth 2.x parameters.
        """
        raw = parse_qs(
            formdata.decode() if isinstance(formdata, bytes) else formdata,
            keep_blank_values=True
        )
        data: dict[str, Any] = {}
        for name, values in raw.items():
            field = cls.model_fields.get(name)
            if field and cls._is_sequence_annotation(field.annotation):
                data[name] = values
            else:
                if len(values) != 1:
                    raise ValueError(f'Duplicate form parameter: {name}')
                data[name] = values[0]
        return cls.model_validate(data)

    def model_dump_form(self) -> str:
        """Return a string holding the parameters encoded as
        ``application/x-www-form-urlencoded``.
        """
        data = self.model_dump(
            mode='json',
            exclude_none=True
        )
        return urlencode(data, doseq=True)

    @functools.cached_property
    def auth_method(self) -> ClientAuthenticationMethod:
        return ClientAuthenticationMethod.NONE

    @property
    def media_type(self):
        match self.__encoding__:
            case Encoding.FORM:
                m = 'application/x-www-form-urlencoded'
            case Encoding.JSON:
                m = 'application/json'
            case _:
                raise NotImplementedError(self.__encoding__)
        return m

    @property
    def server_url(self):
        return self._url

    def get_client_id(
        self,
        backend: 'AbstractAuthorizationBackend[Any]',
        context: 'RequestContext'
    ) -> tuple[str | None, ClientIdentificationMethod]:
        return None, ClientIdentificationMethod.NONE

    def is_authenticating(self) -> bool:
        """Return a boolean indicating if the client is attempting to authenticate."""
        return False

    def reject(
        self,
        error: str,
        description: str,
        *,
        status_code: int = 400,
        uri: str | None = None
    ) -> NoReturn:
        """Reject the OAuth request unconditionally with the given error and
        description.
        """
        raise OAuthException(
            error=error,
            description=description,
            status_code=status_code,
            uri=uri
        )

    def to_bytes(self):
        match self.__encoding__:
            case Encoding.FORM:
                buf = self.model_dump_form().encode('utf-8')
            case Encoding.JSON:
                buf = self.model_dump_json(
                    exclude_none=True
                )
            case _:
                raise NotImplementedError(self.__encoding__)
        return buf