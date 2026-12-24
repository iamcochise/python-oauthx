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

.. autoclass:: AuthorizationServerMetadata
    :members:
    :exclude-members: model_post_init,model_config


.. autoclass:: RequestParameters
    :members:
    :exclude-members: model_post_init,model_config


.. autoclass:: TokenExchangeRequest
    :members:
    :exclude-members: model_post_init,model_config
"""
from ._authorizationservermetadata import AuthorizationServerMetadata
from ._requestparameters import RequestParameters
from ._tokenexchangerequest import TokenExchangeRequest
from ._tokenresponse import TokenResponse


__all__: list[str] = [
    'AuthorizationServerMetadata',
    'RequestParameters',
    'TokenExchangeRequest',
    'TokenResponse',
]