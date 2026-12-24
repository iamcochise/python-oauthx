.. oauthx documentation master file, created by
   sphinx-quickstart on Wed Dec 23 16:07:07 2026.
   You can adapt this file completely to your liking, but it should at least
   contain the root `toctree` directive.
.. toctree::
   :maxdepth: 1
   :hidden:

   api/index

OAuth 2.x for Python
====================
.. module:: oauthx

:mod:`oauthx` is a Python framework to build authorization servers, clients
and resource servers.

With the proliferation of AI agents, increasing public scrutiny on digital
interactions, and tightening regulatory frameworks such as eIDAS 2.0, NIS2,
and the EU AI Act, authenticating and authorizing a counterparty in digital
transactions is a fundamental concern for even the most common applications.
The :mod:`oauthx` package implements the standards designed to solve this
problem: OAuth 2.0 and OpenID.

Key features
============
- Interact with authorization servers using the OAuth 2.x protocol and its
  related standards.
- Modular by design; tightly scoped and verifiable sub-packages.
- Built with modern Python standards: ``async`` and type-hinting.
- Based on proven Python libraries such as :mod:`pydantic`.
- Ready-to-use backend-for-frontend implementation for single-page applications (SPAs).


Why use OAuthX?
===============
- You want to offer a good user experience by enabling registration and login
  with identity providers such as Google or Apple.
- Regulatory or other compliance requirements demand specific features, such
  as mTLS or DPoP.
- You are building a single-page application (SPA) and want a standard
  Backend-for-Frontend (BFF) so OAuth tokens never touch the browser, mitigating
  token theft (and the resulting identity fraud).
- You need modern delegation and identity flows, such as :rfc:`8693` Token
  Exchange for AI agents and distributed microservices, with strict
  :mod:`pydantic` validation.
- You want to integrate multiple authorization servers cleanly using
  :rfc:`8414` metadata discovery without writing custom glue code per provider.


About the author
================
I have over 15 years of experience in software development and highly
available cloud infrastructure. My work centers on practical PKIX,
developer experience, and applied digital security. 


Support this project
====================
If you find :mod:`oauthx` useful and would like to support its
continued development and maintenance, donations can be sent to the
following addresses:

.. code-block:: text

   BTC: bc1qqeag4cx9au4nhzcl0xz4pw2mkhv9h342acnf0y
   -----------------------------------------------
   ETH: 0x9ED4e63c251e9ec3260a9546Ea324e1316729dF4
   -----------------------------------------------
   TAO: 5DAYQ3eJM9w7joM2ynMoiw5t18qPasaHwRdPJSkQ4K5tNrWa