from ._proprietarytokentype import ProprietaryTokenType
from ._granttypeenum import GrantTypeEnum


class ProprietaryGrantType(ProprietaryTokenType):
    __module__: str = 'oauthx.types'
    __forbidden__ = {x for x in GrantTypeEnum}