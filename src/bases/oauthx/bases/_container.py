from typing import Any
from dependency_injector import containers
from dependency_injector import providers

from ._abstractauthorizationbackend import AbstractAuthorizationBackend
from ._abstractstoragebackend import AbstractStorageBackend


__required__: tuple[tuple[str, Any], ...] = (
    ('backend', AbstractAuthorizationBackend),
    ('storage', AbstractStorageBackend),
)


class Container(containers.DeclarativeContainer):
    backend: providers.Provider[AbstractAuthorizationBackend[Any]] = providers.Dependency(
        instance_of=AbstractAuthorizationBackend
    )

    storage: providers.Provider[AbstractStorageBackend] = providers.Dependency(
        instance_of=AbstractStorageBackend
    )

    #: A mapping of domain aliases for :class:`~oauthx.models.Realm` objects. This
    #: is generally a static key-value set to resolve the default realm.
    domain_aliases: providers.Provider[dict[str, str]] = providers.Dependency(
        instance_of=dict,
        default=providers.Factory(dict)
    )

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if cls.__dict__.get('__abstract__', False):
            return

        for attname, injected_cls in __required__:
            if attname not in cls.__dict__:
                raise TypeError(
                    f'{cls.__name__} must define a "{attname}" provider for an '
                    f'{injected_cls.__name__} subclass.'
                )

            provider = cls.providers[attname]
            if isinstance(provider, (providers.Singleton, providers.Factory)):
                target = provider.provides
                if not (isinstance(target, type) and issubclass(target, injected_cls)):
                    raise TypeError(
                        f'{cls.__name__}.{attname} must provide a subclass of {injected_cls.__name__}.'
                    )
            elif isinstance(provider, providers.Dependency):
                target = provider.instance_of
                if not (isinstance(target, type) and issubclass(target, injected_cls)): # type: ignore
                    raise TypeError(
                        f'{cls.__name__}.{attname} Dependency must require {injected_cls.__name__}.'
                    )