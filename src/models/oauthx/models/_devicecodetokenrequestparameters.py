from typing import Literal

import pydantic

from ._tokenrequestparameters import TokenRequestParameters


class DeviceCodeTokenRequestParameters(
    TokenRequestParameters[
        Literal['urn:ietf:params:oauth:grant-type:device_code']
    ]
):
    """The parameters for the Token Endpoint with the Device Authorization
    Grant (:rfc:`8628`).
    """
    __module__: str = 'oauthx.models'

    #: REQUIRED. The device verification code, ``device_code`` from
    #: the device authorization response, defined in Section 3.2 of
    #: :rfc:`8628`.
    device_code: str = pydantic.Field(
        default=...
    )