import pydantic


class TenantConfiguration(pydantic.BaseModel):
    """Specifies the top-level configuration for a :term:`Tenant`,
    the administrative boundary for one or more :term:`Realms <Realm>`.
    See also :class:`Realm`.

    *This class is a stub*.
    """
    __module__: str = 'oauthx.models'

    organization_name: str = pydantic.Field(
        default=...
    )