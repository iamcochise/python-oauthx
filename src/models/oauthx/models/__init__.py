"""
:mod:`oauthx.models` defines datastructures for OAuth 2.x
objects.

Installation
============

The :mod:`oauthx.models` package can be installed from the Python package index:

.. code-block:: bash

   pip install oauthx.models

A development environment can be created by cloning from Github:

.. code-block:: bash

   git clone https://github.com/iamcochise/python-oauthx.git
   cd ./python-oauthx
   make env

API Reference
=============
.. autoclass:: AbstractClient
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: AbstractClientAssertion
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: AbstractClientCredential
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: AuthorizationServerMetadata
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: Client
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: ClientAssertion
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: DeviceCodeTokenRequestParameters
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: JWTSecuredAuthorizationRequestParameters
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: NullClient
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: PlainTextClientSecret
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: Realm
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: RequestContext
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: RequestParameters
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: SingleTenantConfiguration
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: TenantConfiguration
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: TokenRequestParameters
    :members:
    :exclude-members: model_post_init,model_config

.. autoclass:: TokenExchangeRequestParameters
    :members:
    :exclude-members: model_post_init,model_config
"""
from ._abstractclient import AbstractClient
from ._abstractclientassertion import AbstractClientAssertion
from ._abstractclientcredential import AbstractClientCredential
from ._authorizationservermetadata import AuthorizationServerMetadata
from ._client import Client
from ._clientassertion import ClientAssertion
from ._devicecodetokenrequestparameters import DeviceCodeTokenRequestParameters
from ._issuer import Issuer
from ._jwtsecuredauthorizationrequestparameters import JWTSecuredAuthorizationRequestParameters
from ._nullclient import NullClient
from ._plaintextclientsecret import PlainTextClientSecret
from ._realm import Realm
from ._requestcontext import RequestContext
from ._requestparameters import RequestParameters
from ._singletenantconfiguration import SingleTenantConfiguration
from ._tenantconfiguration import TenantConfiguration
from ._tokenrequestparameters import TokenRequestParameters
from ._tokenexchangerequestparameters import TokenExchangeRequestParameters
from ._tokenresponse import TokenResponse


__all__: list[str] = [
    'AbstractClient',
    'AbstractClientAssertion',
    'AbstractClientCredential',
    'AuthorizationServerMetadata',
    'Client',
    'ClientAssertion',
    'DeviceCodeTokenRequestParameters',
    'JWTSecuredAuthorizationRequestParameters',
    'Issuer',
    'NullClient',
    'PlainTextClientSecret',
    'Realm',
    'RequestContext',
    'RequestParameters',
    'SingleTenantConfiguration',
    'TenantConfiguration',
    'TokenRequestParameters',
    'TokenExchangeRequestParameters',
    'TokenResponse',
]