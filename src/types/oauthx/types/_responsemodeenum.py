import enum


class ResponseModeEnum(enum.StrEnum):
    """A :class:`enum.StrEnum` implementation holding the response types
    as specified in [`OpenID Connect Core 1.0`_].
    """
    __module__: str = 'oauthx.types'

    JWT             = 'jwt'
    QUERY           = 'query'
    QUERY_JWT       = 'query.jwt'
    FRAGMENT        = 'fragment'
    FRAGMENT_JWT    = 'fragment.jwt'
    FORM_POST       = 'form_post'
    FORM_POST_JWT   = 'form_post.jwt'
    DIRECT_POST     = 'direct_post'
    DIRECT_POST_JWT = 'direct_post.jwt'
    DC_API          = 'dc_api'
    DC_API_JWT      = 'dc_api.jwt'

    # Draft
    WEB_MESSAGE     = 'web_message'

    def is_proprietary(self):
        return False