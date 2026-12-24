from ._authorizationservermetadatadict import AuthorizationServerMetadataDict


class IssuerMetadataDict(AuthorizationServerMetadataDict):
    """Like :class:`AuthorizationServerMetadataDict`, but includes the
    ``issuer`` member.
    """
    issuer: str