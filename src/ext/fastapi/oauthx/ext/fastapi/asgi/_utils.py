import logging
from typing import Any

import fastapi
from fastapi.routing import APIRoute

from oauthx.types import OAuthException
from ._oauthrequest import OAuthRequest


logger = logging.getLogger('oauthx.http')


def oauth_route_class(cls: type[OAuthRequest[Any]]) -> type[APIRoute]:

    class _OAuthRoute(APIRoute):
        request_class = cls

        def get_route_handler(self):
            original_handler = super().get_route_handler()

            async def handler(request: fastapi.Request) -> fastapi.Response:
                oauth_request = cls(request.scope, request.receive, getattr(request, '_send', None))  # type: ignore
                try:
                    await oauth_request.validate_basic()
                    response = await original_handler(oauth_request)
                except Exception as exc:
                    err_handler = request.app.exception_handlers.get(type(Exception))
                    if err_handler is None:
                        raise
                    if isinstance(exc, OAuthException):
                        logger.debug(
                            'Invalid OAuth request (error: %s, error_description: %s)',
                            exc.error,
                            exc.description,
                        )
                    response = await err_handler(oauth_request, exc)
                response.headers.setdefault('Cache-Control', 'no-store')
                response.headers.setdefault('Pragma', 'no-cache')
                response.headers.setdefault('Referrer-Policy', 'no-referrer')
                response.headers.setdefault('Strict-Transport-Security', 'max-age=31536000; includeSubDomains')
                response.headers.setdefault('X-Content-Type-Options', 'nosniff')
                for k, v in oauth_request.__extra_headers__:
                    response.headers.setdefault(k, v)

                return response

            return handler
    return _OAuthRoute