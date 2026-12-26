from collections.abc import Callable
import functools


def implement[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
        owner = f'{type(args[0]).__name__}.' if args else ''
        raise NotImplementedError(
            f'{owner}{func.__name__}() is not implemented.'
        )

    return wrapped