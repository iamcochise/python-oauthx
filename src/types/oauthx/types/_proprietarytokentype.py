from typing import Any

from pydantic_core import CoreSchema
from pydantic_core import core_schema
from pydantic.json_schema import JsonSchemaValue
from pydantic import GetJsonSchemaHandler

from ._tokentypeenum import TokenTypeEnum


class ProprietaryTokenType(str):
    """Indicates a non-standard token type."""
    __module__: str = 'oauthx.types'
    __forbidden__ = {x for x in TokenTypeEnum}

    @classmethod
    def __get_pydantic_core_schema__(cls, *_: Any) -> CoreSchema:
        return core_schema.json_or_python_schema(
            json_schema=core_schema.no_info_plain_validator_function(cls.fromstring),
            python_schema=core_schema.no_info_plain_validator_function(cls.fromstring),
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
    def fromstring(cls, v: Any):
        if not isinstance(v, str):
            raise ValueError('Must be a string.')
        if v in cls.__forbidden__:
            raise ValueError(f'Invalid value: {v}')
        return cls(v)

    def is_proprietary(self):
        return True