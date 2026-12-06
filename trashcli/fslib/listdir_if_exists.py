from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Iterable, List

from abc import abstractmethod
from trashcli.compat import Protocol


def listdir_if_exists(fs, path):  # type: (_Fs, str) -> Iterable[str]
    if fs.path_exists(path):
        for entry in fs.listdir(path):
            yield entry


class _Fs(Protocol):
    @abstractmethod
    def path_exists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    @abstractmethod
    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError
