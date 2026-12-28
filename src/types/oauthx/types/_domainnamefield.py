import re
from typing import Annotated

import pydantic
import pydantic_core


# REQUIREMENT: All models that use this field must test that the
# logic is respected.

_LABEL_RE = re.compile(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?')


def validate_domain_name(value: str) -> str:
    normalized = value.lower()
    if len(normalized) > 253:
        raise pydantic_core.PydanticCustomError(
            'invalid_domain_name',
            'A domain name MUST NOT exceed 253 characters.'
        )

    labels = normalized.split('.')
    if len(labels) < 2 or labels[-1].isdigit():
        raise pydantic_core.PydanticCustomError(
            'invalid_domain_name',
            'Value must be a valid fully-qualified domain name.'
        )

    for label in labels:
        if not _LABEL_RE.fullmatch(label):
            raise pydantic_core.PydanticCustomError(
                'invalid_domain_name',
                'Domain name labels MUST be 1-63 alphanumeric characters or hyphens '
                'and MUST NOT start or end with a hyphen.'
            )

    return normalized


#: A lowercase RFC 1035 / RFC 1123 domain name (without scheme, path,
#: port, or trailing dot). For use on :mod:`pydantic.BaseModel`.
DomainNameField = Annotated[str, pydantic.AfterValidator(validate_domain_name)]