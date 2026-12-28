import pydantic

from oauthx.types import ScopeType


class TokenResponse(pydantic.BaseModel):
    __module__: str = 'oauthx.models'

    access_token: str
    token_type: str
    expires_in: int | None = None
    refresh_token: str | None = None
    scope: ScopeType = ScopeType()
    
