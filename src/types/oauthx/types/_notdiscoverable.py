from typing import Sequence


class NotDiscoverable(Exception):

    def __init__(self, tried: Sequence[str]) -> None:
        self.tried = tried