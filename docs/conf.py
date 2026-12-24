# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'oauthx'
copyright = '2026, Cochise Ruhulessin'
author = 'Cochise Ruhulessin'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.intersphinx',
    'sphinx.ext.napoleon',
    'sphinx.ext.githubpages',
    'sphinx_immaterial'
]

templates_path = ['_templates']
exclude_patterns = []



# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'python_docs_theme'
html_theme = 'sphinx_immaterial'
html_static_path = ['_static']
html_css_files = ['custom.css']
intersphinx_mapping = {
    'cryptography': ('https://cryptography.io/en/latest/',None),
    'python': ('https://docs.python.org/3', None),
}
add_module_names = False
autodoc_member_order = 'groupwise'
autodoc_class_signature = 'separated'
html_show_sourcelink = False


rst_epilog = """
.. _ETSI GS NFV-SEC 022 V2.7.1: https://www.etsi.org/deliver/etsi_gs/NFV-SEC/001_099/022/02.07.01_60/gs_NFV-SEC022v020701p.pdf
.. _OAuth 2.0 Form Post Response Mode: https://openid.net/specs/oauth-v2-form-post-response-mode-1_0.html
.. _OAuth 2.0 Multiple Response Type Encoding Practices: https://openid.net/specs/oauth-v2-multiple-response-types-1_0.html
.. _IANA OAuth Parameters Registry: https://www.iana.org/assignments/oauth-parameters
.. _IANA-OAUTH: https://www.iana.org/assignments/oauth-parameters
.. _IANA PKCE Code Challenge Methods: https://www.iana.org/assignments/oauth-parameters#pkce-code-challenge-method
.. _OpenID Core: https://openid.net/specs/openid-connect-core-1_0.html
.. _OpenID Connect Core 1.0: https://openid.net/specs/openid-connect-core-1_0.html
.. _OpenID Connect Discovery 1.0: https://openid.net/specs/openid-connect-discovery-1_0.html
.. _OpenID Connect Back-Channel Logout 1.0: https://openid.net/specs/openid-connect-backchannel-1_0.html
.. _OpenID Connect Front-Channel Logout 1.0: https://openid.net/specs/openid-connect-frontchannel-1_0.html
.. _OpenID Connect RP-Initiated Logout 1.0: https://openid.net/specs/openid-connect-rpinitiated-1_0.html
.. _OpenID Connect Session Management 1.0: https://openid.net/specs/openid-connect-session-1_0.html#OPMetadata
.. _OpenID Connect Client-Initiated Backchannel Authentication Flow - Core 1.0: https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html
.. _OpenID Federation 1.0: https://openid.net/specs/openid-federation-1_0.html
.. _Token Status List: https://datatracker.ietf.org/doc/html/draft-ietf-oauth-status-list-22
"""