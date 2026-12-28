import functools
from typing import Generic
from typing import TypeVar

import pydantic

from oauthx.types import ClientAuthenticationMethod


T = TypeVar('T')
A = TypeVar('A')


class AbstractClientAssertion(pydantic.BaseModel, Generic[T, A]):
    """Represents an :rfc:`7521` Client Assertion."""
    __module__: str = 'oauthx.models'

    typ: T
    ass: A

    @functools.cached_property
    def auth_method(self) -> ClientAuthenticationMethod:
        raise NotImplementedError