import functools
import logging
from typing import Generic
from typing import Mapping
from typing import NoReturn
from typing import TypeVar

from oauthx.models import AbstractClient
from oauthx.models import NullClient
from oauthx.models import Realm
from oauthx.models import RequestContext
from oauthx.models import RequestParameters
from oauthx.models import TokenExchangeRequestParameters
from oauthx.types import AuthorizationServerEndpointType
from oauthx.types import ClientAuthenticationMethod
from oauthx.types import OAuthException
from oauthx.types import TokenTypeEnum
from ._abstractstoragebackend import AbstractStorageBackend
from ._utils import implement


R = TypeVar('R')


class AbstractAuthorizationBackend(Generic[R]):
    __module__: str = 'oauthx.bases'
    aliases: Mapping[str, str]
    storage: AbstractStorageBackend

    @implement
    async def validate_request(self, request: R):
        """Validate an incoming request. This is the only framework-specific
        method on :class:`AbstractAuthorizationBackend`. It **must** call
        :meth:`on_context_created()` after performing the validation logic.
        
        See the below :mod:`fastapi` example:

        .. code-block::

            import oauthx.bases


            class FastAPIAuthorizationBackend(
                oauthx.bases.AbstractAuthorizationBackend[fastapi.Request]
            ):

                async def validate_request(
                    self,
                    request: fastapi.Request
                ) -> None:
                    ctx = self.context_factory(request.method, request.headers)
                    params = extract_oauth_params(request)
                    # ... validation logic.
                    await self.on_context_created(ctx, params)
        """
        ...

    async def current_client(
        self,
        context: RequestContext,
        params: RequestParameters
    ) -> AbstractClient:
        """Return a :class:`AbstractClient` implementation based on the request parameters.
        Note that this does not authenticate the client.
        """
        client = NullClient()
        if (client_id := self.identify_client(context, params)) is not None:
            client = await self.storage.client(client_id, sync=False) or client
        context.client = client
        return client

    async def on_client_identified(
        self,
        context: RequestContext,
        params: RequestParameters,
        client: AbstractClient
    ) -> None:
        """Hook that is invoked when the :term:`Client` is identified."""
        pass

    def on_client_invalid_realm(
        self,
        context: RequestContext,
        params: RequestParameters,
        client: AbstractClient
    ) -> NoReturn:
        """Invoked when the :term:`Client` is identified but does not belong to
        the current :term:`Realm`."""
        # Include some cryptic message since if a client does not match the realm,
        # it is assumed to be a probe.
        raise OAuthException(
            error='invalid_request',
            description=(
                'The request is missing a required parameter, includes an invalid '
                'parameter value, includes a parameter more than once, or is '
                'otherwise malformed.'
            ),
            status_code=400
        )

    async def on_context_created(
        self,
        context: RequestContext,
        params: RequestParameters
    ) -> None:
        """Handles :term:`Realm` and :term:`Client` identification."""
        context.realm_id = self.build_realm_identifier(context, self.aliases)
        if (realm := await self.storage.realm(context.realm_id, sync=False)) is None:
            # This should simple produce a 404 error.
            raise self.storage.DoesNotExist(context.realm_id)
        realm.add_to_context(context)

        # Return immediately if the endpoint does not need a client. This is
        # True for the Authorization Server Metadata endpoint and the JSON
        # Web Key Set (JWKS) endpoint.
        if not context.endpoint in {
            AuthorizationServerEndpointType.METADATA,
            AuthorizationServerEndpointType.JWKS
        }:
            return

        # A client is bound to a realm (in the default implementation its
        # domain). This is a security boundary: while client identifiers
        # are assumed to be globally unique, the authorization server may
        # serve multiple domains (realms). It thus requires a check that
        # the identifier client is actually in the current realm.
        client = await self.current_client(context, params)
        if client.is_identified():
            if not client.in_realm(context.realm_id):
                self.on_client_invalid_realm(context, params, client)
                assert False, f"{type(self).__name__}.on_client_invalid_realm() must raise an exception."
            await self.on_client_identified(context, params, client)

        match context.is_authenticating(params):
            case False:
                if client.is_confidential():
                    context.log(
                        logging.INFO,
                        'Confidential client did not provide credentials (client_id: %s)',
                        context.client_id
                    )
                    self.fail_client_authentication(context, params, client)
                    assert False
            case True:
                self.discover_client_auth_method(context, params, client)
                if not context.can_client_authenticate():
                    self.forbid_client_authentication(context, params, client)
                    assert False
                if not client.is_confidential():
                    self.fail_client_authentication(context, params, client)
                    assert False
                if not client.allows_auth_method(context.client_auth_method):
                    self.fail_client_authentication(context, params, client)
                    assert False
                raise NotImplementedError(
                    'Client authentication is not implemented '
                    f'(using: "{context.client_auth_method}")'
                )

        # TODO: some assertions about the client state.

        # This is were request validation start.
        if context.has_parameters():
            await self.validate_params(params, context, realm, client)

    @functools.singledispatchmethod
    async def validate_params(
        self,
        params: RequestParameters,
        context: RequestContext,
        realm: Realm,
        client: AbstractClient
    ) -> None:
        """Validates the OAuth 2.x request parameters."""
        raise NotImplementedError(f'Endpoint not implemented: {context.endpoint}')

    @validate_params.register
    async def _(
        self,
        params: TokenExchangeRequestParameters,
        context: RequestContext,
        realm: Realm,
        client: AbstractClient
    ):
        context.log(
            logging.INFO,
            "Validating RFC 8693 Token Exchange Request (client: %s)",
            context.client_id
        )
        return await self.validate_token_exchange(context, realm, client, params)

    async def validate_token_exchange(
        self,
        context: RequestContext,
        realm: Realm,
        client: AbstractClient,
        params: TokenExchangeRequestParameters
    ):
        #: TODO: This will need some kind of plugin system.
        if params.subject_token_type not in {TokenTypeEnum.JWT, TokenTypeEnum.ID_TOKEN}:
            params.reject(
                'invalid_request',
                "Other subject token types than JWT are not supported."
            )
            assert False
        if params.actor_token:
            params.reject(
                'invalid_request',
                'The "actor_token" parameter is not supported.'
            )
            assert False
        if params.requested_token_type not in {None, TokenTypeEnum.ACCESS_TOKEN, TokenTypeEnum.JWT}:
            params.reject(
                'invalid_request',
                'Only an RFC 9068 access token may be requested.'
            )
            assert False



    def build_realm_identifier(
        self,
        context: RequestContext,
        aliases: Mapping[str, str] | None = None
    ) -> str:
        """Return a string holding the :term:`Realm Identifier` based on the request
        parameters. The default implementation returns the (aliased) ``Host`` header
        value.
        """
        return self.domain_alias(context.host.partition(':')[0], aliases or {})

    def context_factory(
        self,
        endpoint: AuthorizationServerEndpointType,
        method: str,
        headers: Mapping[str, str]
    ) -> RequestContext:
        return RequestContext(
            endpoint=endpoint,
            http_method=method,
            http_headers=dict(headers)
        )

    def discover_client_auth_method(
        self,
        context: RequestContext,
        params: RequestParameters,
        client: AbstractClient
    ) -> ClientAuthenticationMethod:
        if context.client_auth_method != 'none':
            if params.is_authenticating():
                self.fail_client_authentication(context, params, client)
                assert False
        else:
            context.client_auth_method = params.auth_method
        return context.client_auth_method

    def domain_alias(self, hostname: str, aliases: Mapping[str, str]) -> str:
        """Return the alias for `hostname`, or `hostname` if it has no
        alias. The default implementation does not implement domain aliases,
        so it always returns `hostname`.
        """
        return aliases.get(hostname, hostname)

    def fail_client_authentication(
        self,
        context: RequestContext,
        params: RequestParameters,
        client: AbstractClient
    ) -> NoReturn:
        raise OAuthException(
            error='invalid_client',
            description='Client authentication failed.',
            status_code=401
        )

    def forbid_client_authentication(
        self,
        context: RequestContext,
        params: RequestParameters,
        client: AbstractClient
    ) -> NoReturn:
            raise OAuthException(
                error='invalid_request',
                description=(
                    f'Client authentication is not allowed on the {context.endpoint} '
                    'endpoint.'
                ),
                status_code=400
            )

    def identify_client(
        self,
        context: RequestContext,
        params: RequestParameters
    ) -> str | None:
        """Identifies the requesting client based on the request header and the
        OAuth parameters. Update the context to specify the client identification
        method.
        """
        # The client_id may be found in either the request parameters, the
        # Authorization header, or the client assertion.
        client_id, method = params.get_client_id(self, context)
        if client_id is not None:
            context.client_id = client_id
            context.client_ident_method = method
        return client_id

    def is_authenticating(
        self,
        context: RequestContext,
        params: RequestParameters
    ) -> bool:
        """Return a boolean indicating if the client is authenticating, based on the
        request headers and OAuth parameters.
        """
        h = context.get_header('Authorization') or ''
        return params.is_authenticating() or h.startswith('basic ')