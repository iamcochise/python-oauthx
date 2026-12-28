from typing import ClassVar

import pydantic

from oauthx.types import ClientAuthenticationMethod


class AbstractClientCredential(pydantic.BaseModel):
    """The base class for all client credential types."""
    __module__: str = 'oauthx.models'
    model_config = {'frozen': True}

    #: Specifies the supported methods on the subclass.
    __methods__: ClassVar[set[ClientAuthenticationMethod]]

    def supports(self, method: ClientAuthenticationMethod) -> bool:
        """Return a boolean indicating if the credential supports
        the given authentication method.
        """
        return method in self.__methods__