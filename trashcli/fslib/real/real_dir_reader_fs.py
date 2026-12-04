from __future__ import absolute_import

from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Iterable, List

from trashcli.fslib.protocols.fs import Fs
from trashcli.fslib.protocols.path_exists import PathExists
from trashcli.fslib.real.real_entries_if_dir_exists import RealEntriesIfDirExists


class RealDirReaderFs(PathExists):
    def __init__(self, fs):  # type: (Fs) -> None
        self.fs = fs

    def entries_if_dir_exists(self, path):  # type: (str) -> Iterable[str]
        return RealEntriesIfDirExists(self.fs).entries_if_dir_exists(path)

    def path_exists(self, path):  # type: (str) -> bool
        return self.fs.path_exists(path)

    def listdir(self, path):  # type: (str) -> List[str]
        return self.fs.listdir(path)
