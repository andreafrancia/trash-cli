from abc import abstractmethod

from trashcli.compat import TYPE_CHECKING
if TYPE_CHECKING:
    from typing import Iterable, List

from trashcli.fslib.protocols.entries_if_dir_exists import EntriesIfDirExists
from trashcli.compat import Protocol


class RealEntriesIfDirExists(EntriesIfDirExists):
    class Fs(Protocol):
        @abstractmethod
        def path_exists(self, path):  # type: (str) -> bool
            raise NotImplementedError

        @abstractmethod
        def listdir(self, path):  # type: (str) -> List[str]
            raise NotImplementedError

    def __init__(self, fs):  # type: (Fs) -> None
        self.fs = fs

    def entries_if_dir_exists(self, path):  # type: (str) -> Iterable[str]
        if self.fs.path_exists(path):
            for entry in self.fs.listdir(path):
                yield entry
