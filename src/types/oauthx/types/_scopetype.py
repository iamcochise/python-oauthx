import re
from typing import Any
from typing import Self

from pydantic_core import CoreSchema
from pydantic_core import core_schema
from pydantic.json_schema import JsonSchemaValue
from pydantic import GetJsonSchemaHandler


class ScopeType(set[str]):
    """A :class:`set` subclass that represents an OAuth 2.x scope. It may
    be used on a :class:`pydantic.BaseModel` to validate and serialize as
    a space-separated string.
    """
    _TOKEN_RE = re.compile(r'[\x21\x23-\x5b\x5d-\x7e]+')

    @classmethod
    def __get_pydantic_core_schema__(cls, *_: Any) -> CoreSchema:
        return core_schema.json_or_python_schema(
            json_schema=core_schema.no_info_plain_validator_function(cls.validate_json),
            python_schema=core_schema.no_info_plain_validator_function(cls.validate_python),
            serialization=core_schema.plain_serializer_function_ser_schema(str),
        )

    @classmethod
    def __get_pydantic_json_schema__(
        cls,
        _: CoreSchema,
        handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        return handler(core_schema.str_schema())

    @classmethod
    def _validate(cls, tokens: list[str] | set[str]) -> Self:
        if not tokens:
            raise ValueError('Scope cannot be empty.')
        for token in tokens:
            if not cls._TOKEN_RE.fullmatch(token):
                raise ValueError(f'Invalid RFC 6749 scope token: {token!r}')
        return cls(tokens)

    @classmethod
    def validate_json(cls, v: Any) -> Self:
        if not isinstance(v, str):
            raise ValueError('Input must be a string.')
        if not v:
            raise ValueError('Scope cannot be empty.')
        tokens = v.split(' ')
        if '' in tokens:
            raise ValueError('Scopes must be separated by a single ASCII space.')
        return cls._validate(tokens)

    @classmethod
    def validate_python(cls, v: Any) -> Self:
        if isinstance(v, cls):
            return cls._validate(v)
        if isinstance(v, str):
            return cls.validate_json(v)
        if isinstance(v, (set, frozenset, list, tuple)):
            if not all(isinstance(x, str) for x in v): # type: ignore
                raise ValueError('All scope tokens must be strings.')
            return cls._validate(list(v)) # type: ignore
        raise ValueError('Input must be a string or collection of strings.')

    def __str__(self) -> str:
        return ' '.join(sorted(self))