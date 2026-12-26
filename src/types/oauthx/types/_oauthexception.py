import json
import urllib.parse

from ._oautherrorparameters import OAuthErrorParameters


class OAuthException(Exception):
    __module__: str = 'oauthx.types'
    error: str
    description: str
    status_code: int
    uri: str | None

    def __init__(
        self,
        error: str,
        description: str,
        *,
        uri: str | None = None,
        status_code: int = 400,
    ):
        """The :class:`~aegisx.types.OAuthException` is the base class for all
        OAuth 2.x related error conditions.

        The `error`, `description`, and `uri` arguments specify the ``error``,
        ``error_description``, and ``error_uri`` as specified in :rfc:`6749`. The
        `uri` argument is optional.

        The `status_code` argument sets the status code for the web framework to
        set on the HTTP response. It defaults to ``400``.
        """
        super().__init__(description)
        self.error = error
        self.description = description
        self.status_code = status_code
        self.uri = uri

    def to_dict(
        self,
        state: str | None = None,
        iss: str | None = None
    ) -> OAuthErrorParameters:
        params: OAuthErrorParameters = {
            'error': self.error,
            'error_description': self.description,
        }
        if self.uri is not None:
            params['error_uri'] = self.uri
        if iss is not None:
            params['iss'] = iss
        if state is not None:
            params['state'] = state
        return params

    def form(
        self,
        state: str | None = None,
        iss: str | None = None
    ) -> str:
        """Represent the :class:`OAuthException` as form data."""
        return urllib.parse.urlencode(self.to_dict(state=state, iss=iss))

    def json(
        self,
        state: str | None = None,
        iss: str | None = None,
        indent: int | None = None
    ) -> str:
        """Represent the :class:`OAuthException` as a string holding a JSON object."""
        return json.dumps(self.to_dict(state=state, iss=iss), indent=indent)