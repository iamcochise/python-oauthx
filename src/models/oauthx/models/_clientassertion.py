import functools
from typing import Annotated

import pydantic

from ._jsonwebtokenclientassertion import JSONWebTokenClientAssertion


class ClientAssertion(
    pydantic.RootModel[
        Annotated[
            JSONWebTokenClientAssertion,
            pydantic.Field(discriminator='typ')
        ]
    ]
):
    __module__: str = 'oauthx.models'

    @functools.cached_property
    def auth_method(self):
        return self.root.auth_method