"""
Overview
========
.. currentmodule:: oauthx.client

The :mod:`oauthx.client` package provides an interface to inspect and
interact with OAuth 2.x authorization servers. The central object in
this interface is the :class:`ClientManager`.

In the OAuth 2.0 model a Client is an application that requests access to
protected resources on behalf of the resource owner (user), or on its own
behalf. It interacts with the authorization server to obtain tokens for
accessing those protected resources.

Installation
============
The :mod:`oauthx.client` package can be installed from the Python package index:

.. code-block:: bash

   pip install oauthx.client


A development environment can be created by cloning from Github:

.. code-block:: bash

   git clone https://github.com/iamcochise/python-oauthx.git
   cd ./python-oauthx
   make env


Basic usage
===========
Start a Python shell by running ``python -m asyncio`` in your terminal. This
allows the use of the ``await`` keyword. Alternatively, you can spawn a Docker
container holding the :mod:`oauthx` packages:

.. code-block:: bash

    docker run --pull=always --rm -it cochise/python-oauthx


Configuring an authorization server
-----------------------------------
A :class:`ClientManager` instance provides an interface to configure and discover
authorization servers. These may be configured separately from an actual OAuth 2.0
client, as not all interfactions with an authorization server require a client.

.. literalinclude:: ../../src/client/tests/test_example_basic.py
    :language: python
    :dedent: 4
    :start-after: # [start: example1]
    :end-before: # [end: example1]

Not all authorization servers can be dynamically discovered. For example, the GitHub authorization
server must be statically configured:

.. literalinclude:: ../../src/client/tests/test_example_basic.py
    :language: python
    :dedent: 4
    :start-after: # [start: example2]
    :end-before: # [end: example2]


Public interface
================

.. autoclass:: ClientManager
    :class-doc-from: class
    :exclude-members: __new__,request
    :members:
"""
from ._clientconfig import ClientConfig
from ._clientmanager import ClientManager


__all__: list[str] = [
    'ClientConfig',
    'ClientManager'
]