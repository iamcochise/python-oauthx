import urllib.parse

import httpx
import pydantic

from oauthx.models import AuthorizationServerMetadata
from oauthx.types import IssuerField
from oauthx.types import NotDiscoverable


class ClientConfig(pydantic.BaseModel):
    issuer: IssuerField = pydantic.Field(
        default=...,
        frozen=True
    )

    client_id: str | None = pydantic.Field(
        default=None,
        frozen=True
    )

    metadata: AuthorizationServerMetadata = pydantic.Field(
        default_factory=lambda data: AuthorizationServerMetadata.model_validate({
            'issuer': data.get('issuer')
        })
    )

    @property
    def key(self):
        return (self.issuer, self.client_id)

    async def discover(
        self,
        http: httpx.AsyncClient,
        metadata_url: str | None = None,
        timeout: float = 15.0
    ):
        urls = [metadata_url] if metadata_url else self.metadata.metadata_urls
        for metadata_url in urls:
            try:
                response = await http.get(
                    url=metadata_url,
                    headers={'Accept': 'application/json'},
                    follow_redirects=True,
                    timeout=timeout
                )
                response.raise_for_status()
            except httpx.HTTPStatusError:
                continue
            else:
                self.metadata = AuthorizationServerMetadata.model_validate_json(
                    response.content,
                    context={'issuer': self.issuer}
                )
                break
        else:
            raise NotDiscoverable(tried=urls)
