from typing import Any
from typing import Annotated

import pydantic
from aegisx.ext.jws import JSONWebSignature



def decode_compact(v: Any):
    return JSONWebSignature.model_validate_compact(v)



JOSECompactEncoded = Annotated[
    JSONWebSignature,
    pydantic.BeforeValidator(decode_compact)
]