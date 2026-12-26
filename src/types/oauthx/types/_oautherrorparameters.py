from typing import TypedDict
from typing import NotRequired


class OAuthErrorParameters(TypedDict):
    error: str
    error_description: NotRequired[str]
    error_uri: NotRequired[str]
    iss: NotRequired[str]
    state: NotRequired[str]