import pytest


@pytest.mark.asyncio
async def test_example():
    # [start: example1]
    from oauthx.client import ClientManager

    manager = ClientManager()

    # Register an authorization server. For this example the Google
    # OAuth 2.0 server is used. It can be discovered using the RFC 8414
    # protocol.
    manager.register_issuer('https://accounts.google.com', alias='google')

    # You can also specify a default issuer when instantiating a ClientManager.
    manager = ClientManager('https://accounts.google.com', alias='google')

    # Before doing anything, call ClientManager.discover(). This loads
    # the OAuth 2.0 configurations from the servers' endpoint
    await manager.discover()

    # [end: example1]

    # [start: example2]

    manager.register_issuer(
        'https://github.com',
        alias='github',
        authorization_endpoint='https://github.com/login/oauth/authorize',
        token_endpoint='https://github.com/login/oauth/access_token',
        device_authorization_endpoint='https://github.com/login/device/code',
        grant_types_supported=[
            'authorization_code',
            'device_code',
            'refresh_token'
        ]
    )
    # [end: example2]