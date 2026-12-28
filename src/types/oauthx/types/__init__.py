"""
:mod:`oauthx.types` is the type library for :mod:`oauthx`.

Installation
============

The :mod:`oauthx.types` package can be installed from the Python package index:

.. code-block:: bash

   pip install oauthx.types

A development environment can be created by cloning from Github:

.. code-block:: bash

   git clone https://github.com/iamcochise/python-oauthx.git
   cd ./python-oauthx
   make env

API Reference
=============
.. autoclass:: AuthorizationServerEndpointType
    :members:
    :exclude-members: __new__

.. autoclass:: AuthorizationServerMetadataDict
    :members:

.. autoclass:: ClientAuthenticationMethod
    :members:
    :exclude-members: __new__

.. autoclass:: ClientIdentificationMethod
    :members:
    :exclude-members: __new__

.. class:: DomainNameField

    A lowercase :rfc:`1035` / :rfc:`1123` domain name (without scheme, path,
    port, or trailing dot). For use on :mod:`pydantic.BaseModel`.

.. autoclass:: Encoding
    :members:
    :exclude-members: __new__

.. autoclass:: GrantTypeEnum
    :members:
    :exclude-members: __new__

.. class:: IssuerField

    An :rfc:`9207` issuer identifier (``iss``) for authorization responses.
    Also used with the :rfc:`8414` Authorization Server Metadata ``issuer``
    parameter. For use on :mod:`pydantic.BaseModel`.

.. autoclass:: IssuerMetadataDict
    :members:
    :exclude-members: __new__

.. autoclass:: IssuerMismatch
    :show-inheritance:
    :members:
    :exclude-members: __new__

.. class:: JOSECompactEncoded

    A compact encoded JSON Web Signature (JWS) or JSON Web
    Encryption (JWE).

.. autoclass:: NotDiscoverable
    :show-inheritance:
    :members:
    :exclude-members: __new__

..autoclass:: OAuthException
    :members:
    :exclude-members: __new__

.. autoclass:: ProprietaryGrantType
    :members:
    :exclude-members: __new__

.. autoclass:: ProprietaryTokenType
    :members:
    :exclude-members: __new__

.. autoclass:: ResponseTypeEnum
    :members:
    :exclude-members: __new__

.. class: ResponseTypeField

    While `OAuth 2.0 Multiple Response Type Encoding Practices`_ does not dictate
    an ordering when using multiple response type, :class:`ResponseTypeEnum`
    assumes a certain ordering. :class:`ResponseTypeField` is an annotations
    that may be used on a :class:`pydantic.BaseModel` to normalize the
    ordering.

.. autoclass:: ResponseModeEnum
    :members:
    :exclude-members: __new__

.. autoclass:: ScopeType
    :members:
    :exclude-members: __new__
    :show-inheritance:

.. autoclass:: TokenTypeEnum
    :members:
    :exclude-members: __new__
"""
from ._authorizationserverendpointtype import AuthorizationServerEndpointType
from ._authorizationservermetadatadict import AuthorizationServerMetadataDict
from ._clientauthenticationmethod import ClientAuthenticationMethod
from ._clientidentificationmethod import ClientIdentificationMethod
from ._domainnamefield import DomainNameField
from ._encoding import Encoding
from ._granttypeenum import GrantTypeEnum
from ._issuerfield import IssuerField
from ._issuermetadatadict import IssuerMetadataDict
from ._issuermismatch import IssuerMismatch
from ._josecompactencoded import JOSECompactEncoded
from ._notdiscoverable import NotDiscoverable
from ._pkcechallengemethod import PKCEChallengeMethod
from ._oauthexception import OAuthException
from ._proprietarygranttype import ProprietaryGrantType
from ._proprietarytokentype import ProprietaryTokenType
from ._responsetypeenum import ResponseTypeEnum
from ._responsetypefield import ResponseTypeField
from ._responsemodeenum import ResponseModeEnum
from ._scopetype import ScopeType
from ._subjectidentifier import SubjectIdentifier
from ._tokentypeenum import TokenTypeEnum


__all__: list[str] = [
    'AuthorizationServerEndpointType',
    'AuthorizationServerMetadataDict',
    'ClientAuthenticationMethod',
    'ClientIdentificationMethod',
    'DomainNameField',
    'Encoding',
    'IssuerField',
    'GrantTypeEnum',
    'IssuerMetadataDict',
    'IssuerMismatch',
    'JOSECompactEncoded',
    'NotDiscoverable',
    'PKCEChallengeMethod',
    'OAuthException',
    'ProprietaryGrantType',
    'ProprietaryTokenType',
    'ResponseModeEnum',
    'ResponseTypeEnum',
    'ResponseTypeField',
    'ScopeType',
    'SubjectIdentifier',
    'TokenTypeEnum'
]