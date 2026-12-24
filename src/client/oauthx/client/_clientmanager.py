import asyncio
import logging
import re
from typing import overload
from types import TracebackType
from typing import Unpack
from typing import Self

import httpx
import pydantic

from oauthx.models import AuthorizationServerMetadata
from oauthx.models import RequestParameters
from oauthx.models import TokenResponse
from oauthx.types import AuthorizationServerMetadataDict
from oauthx.types import NotDiscoverable
from oauthx.types import IssuerMismatch


DEFAULT_LOGGER: logging.Logger = logging.getLogger(__name__)


class ClientManager:
    """Provides an interface to manage multiple OAuth 2.x client
    configurations.
    """
    __module__: str = 'oauthx.client'
    __aliases: dict[str, str]
    __issuers: dict[str, AuthorizationServerMetadata]
    default_timeout: float = 15.0

    @staticmethod
    def request(
        client: httpx.AsyncClient,
        metadata: AuthorizationServerMetadata,
        obj: RequestParameters,
        url: str | None = None
    ) -> httpx.Request:
        """Create a :class:`httpx.Request` to the authorization server using a
        :class:`~oauthx.models.Request` instance.

        If the server metadata did not specify an endpoint URL, it must be
        provided using the `url` parameter.
        """
        target = url or metadata.endpoint_url(obj)
        if not target:
            raise ValueError('The `url` parameter is required.')
        return client.build_request(
            method='POST',
            url=target,
            content=obj.to_bytes(),
            headers={'Content-Type': obj.media_type},
        )

    @property
    def default_issuer(self):
        return (
            self.__issuers[self.__default_issuer]
            if self.__default_issuer in self.__issuers else
            None
        )

    def __init__(
        self,
        issuer: str | AuthorizationServerMetadata | None = None,
        alias: str | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        logger: logging.Logger | None = None
    ):
        """The :class:`ClientManager` class may be instantiated with optional
        arguments.

        The `issuer` argument specifies the default issuer for this instance. It follows
        the same behavior as with :meth:`register_issuer()`. The same applies to the
        `alias` argument.

        The `transport` argument is either ``None`` or a :class:`httpx.AsyncBaseTransport`
        implementation, that is used by the internal :class:`httpx.AsyncClient` instance.

        The default logger may be overridden with the `logger` argument.
        """
        self.logger = logger or DEFAULT_LOGGER
        self.__default_issuer = None
        self.__aliases = {}
        self.__issuers = {}
        if issuer is not None:
            default = self.register_issuer(issuer, alias=alias)
            self.__default_issuer = default.issuer
        self.__transport = transport
        self.__lock = asyncio.Lock()
        self.__http = self.__initialize_client()

    def issuer(self, issuer: str) -> AuthorizationServerMetadata | None:
        """Look up an issuer from the internal registry and return its
        :class:`~oauthx.models.AuthorizationServerMetadata` object, or
        ``None`` if it is not registered.
        """
        if (aliased := self.__aliases.get(issuer)) is not None:
            issuer = aliased
        return self.__issuers.get(issuer.rstrip('/'))

    @overload
    def register_issuer(
        self,
        issuer: AuthorizationServerMetadata,
        alias: str | None = None,
    ) -> AuthorizationServerMetadata: ...

    @overload
    def register_issuer(
        self,
        issuer: str,
        alias: str | None = None,
        **kwargs: Unpack[AuthorizationServerMetadataDict],
    ) -> AuthorizationServerMetadata: ...

    def register_issuer(
        self,
        issuer: str | AuthorizationServerMetadata,
        alias: str | None = None,
        **kwargs: Unpack[AuthorizationServerMetadataDict]
    ) -> AuthorizationServerMetadata:
        """Registers the OAuth 2.x authorization server `issuer` with the
        :class:`ClientManager`.

        The `issuer` parameter is either a string corresponding to the base
        URL of the authorization server (e.g. the ``iss`` parameter) or a
        :class:`~oauthx.models.AuthorizationServerMetadata` instance.

        The `alias` parameter specifies an alias for the given `issuer`. It
        must be a string consisting of lowercase alphanumeric characters.

        If the issuer is not discoverable (see :rfc:`8414`), then its endpoints
        and other parameters may be provided as keyword arguments. Refer to the
        :class:`~oauthx.models.AuthorizationServerMetadata` class for the names and
        meanings of these keyword arguments.
        """
        if isinstance(issuer, str):
            if (metadata := self.issuer(issuer)) is not None:
                metadata = AuthorizationServerMetadata.model_validate({
                    **metadata.model_dump(exclude_unset=True),
                    **kwargs
                })
            else:
                metadata = AuthorizationServerMetadata(issuer=issuer.rstrip('/'))
        else:
            metadata = issuer.model_validate({
                **issuer.model_dump(exclude_unset=True),
                **kwargs
            })
        self.__issuers[metadata.issuer] = metadata
        if alias is not None:
            if not re.fullmatch(r'[a-z0-9]+', alias):
                raise ValueError(
                    'The `alias` argument must be a string consisting of lowercase '
                    'alphanumeric characters.'
                )
            existing = self.__aliases.get(alias)
            if existing is not None and existing != metadata.issuer:
                raise ValueError(f'Alias in use: {alias}')
            self.__aliases[alias] = metadata.issuer
        return metadata

    async def discover(self) -> None:
        """Invoke the :rfc:`8414` metadata endpoints of the configured
        authorization servers to obtain their parameters. This method
        must be called prior to other interactions with the servers.

        Authorization servers that are not reachable, did not provide metadata
        endpoints, or sent invalid metadata, are ignored.
        """
        async with self.__lock:
            futures: dict[str, asyncio.Future[AuthorizationServerMetadata]] = {}
            for metadata in list(self.__issuers.values()):
                if metadata.is_discovered():
                    continue
                futures[metadata.issuer] = asyncio.ensure_future(self._discover_issuer(self.__http, metadata))
            if futures:
                await asyncio.wait(futures.values(), return_when='ALL_COMPLETED')
                for issuer, future in futures.items():
                    try:
                        metadata = future.result()
                    except (IssuerMismatch, NotDiscoverable):
                        self.logger.critical('Server discovery failed for issuer %s', issuer)
                        continue
                    self.__issuers[metadata.issuer] = metadata

    async def exchange(
        self,
        issuer: str | None = None
    ) -> TokenResponse:
        """Perform an :rfc:`8693` token exchange with the authorization server.
        
        The `iss` parameter specifies the authorization server. If `iss` is ``None``,
        then the default authorization server is used. If no default is configured
        and `iss` is ``None`` or points to an unknown issuer, an exception is raised.
        """
        raise NotImplementedError

    async def __aenter__(self) -> Self:
        await self.__http.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None
    ) -> None:
        await self.__http.__aexit__(exc_type, exc, tb)
        return None

    async def _discover_issuer(
        self,
        http: httpx.AsyncClient,
        metadata: AuthorizationServerMetadata,
        timeout: float = 15.0
    ) -> AuthorizationServerMetadata:
        tried: list[str] = []
        for metadata_url in metadata.metadata_urls:
            try:
                response = await http.get(
                    url=metadata_url,
                    headers={'Accept': 'application/json'},
                    follow_redirects=True,
                    timeout=timeout
                )
                response.raise_for_status()
                metadata = AuthorizationServerMetadata.model_validate_json(
                    response.content,
                    context={'issuer': metadata.issuer}
                )
                break
            except httpx.HTTPStatusError:
                self.logger.debug(
                    'Authorization server does not provide %s',
                    metadata_url
                )
                continue
            except httpx.RequestError:
                # Common network exceptions.
                self.logger.critical(
                    'Unable to discover authorization server metadata (url: %s)',
                    metadata_url
                )
                continue
            except pydantic.ValidationError as e:
                self.logger.critical(
                    'Not a valid RFC 8414 discovery document (url: %s)',
                    metadata_url
                )
                continue
            except IssuerMismatch as e:
                self.logger.critical(
                    'Issuer identifier in metadata did not match the '
                    'expected issuer identifier (expected: %s, actual: %s, url: %s)',
                    e.expected,
                    e.actual,
                    metadata_url
                )
                raise
            finally:
                tried.append(metadata_url)
        else:
            raise NotDiscoverable(tried=tried)
        return metadata

    def __initialize_client(self):
        return httpx.AsyncClient(
            transport=self.__transport,
            timeout=self.default_timeout
        )