import enum


class SubjectIdentifier(enum.StrEnum):
    __module__: str = 'oauthx.types'

    PAIRWISE = 'pairwise'
    PUBLIC   = 'public'