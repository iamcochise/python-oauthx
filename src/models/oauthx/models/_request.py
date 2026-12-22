from typing import get_args
from typing import get_origin
from typing import Any
from typing import Union
from types import UnionType

from urllib.parse import parse_qs
from urllib.parse import urlencode

import pydantic


class Request(pydantic.BaseModel):
    """The base class for all Open Authorization 2.x requests."""
    model_config = {'extra': 'ignore'}

    @staticmethod
    def _is_sequence_annotation(annotation: Any) -> bool:
        origin = get_origin(annotation)
        if origin in (list, set, frozenset, tuple):
            return True
        if origin in (Union, UnionType):
            return any(Request._is_sequence_annotation(a) for a in get_args(annotation))
        return False

    @classmethod
    def model_validate_form(cls, formdata: bytes | str):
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
        data = self.model_dump(mode='json', exclude_none=True)
        return urlencode(data, doseq=True)