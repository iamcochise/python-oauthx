import urllib.parse
from typing import Annotated

import pydantic
import pydantic_core


# REQUIREMENT: All models that use this field must test that the
# logic is respected.


def validate_issuer(value: str) -> str:
    parsed = urllib.parse.urlsplit(value)
    if parsed.scheme != 'https' or not parsed.netloc or parsed.query or parsed.fragment:
        raise pydantic_core.PydanticCustomError(
            'oauth_invalid_parameter',
            'The "issuer" MUST be an https URL without query or fragment components.'
        )
    return value


#: An :rfc:`9207` issuer identifier (``iss``) for authorization responses.
#: Also used with the :rfc:`8414` Authorization Server Metadata ``issuer``
#: parameter. For use on :mod:`pydantic.BaseModel`.
IssuerField = Annotated[str, pydantic.AfterValidator(validate_issuer)]