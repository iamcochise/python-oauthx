from typing import Annotated
from typing import Any

import pydantic

from ._responsetypeenum import ResponseTypeEnum


_CANONICAL_MAP: dict[frozenset[str], ResponseTypeEnum] = {
    frozenset(m.value.split()): m for m in ResponseTypeEnum
}


def _normalize_response_type(v: Any) -> Any:
    if isinstance(v, str) and v:
        tokens = v.split(' ')
        if '' not in tokens:
            key = frozenset(tokens)
            if len(tokens) == len(key) and key in _CANONICAL_MAP:
                v = _CANONICAL_MAP[key]
    return v


ResponseTypeField = Annotated[ResponseTypeEnum, pydantic.BeforeValidator(_normalize_response_type)]