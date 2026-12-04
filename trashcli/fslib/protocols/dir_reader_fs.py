from __future__ import absolute_import

from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import List
from abc import abstractmethod

from trashcli.compat import Protocol

from trashcli.fslib.protocols.entries_if_dir_exists import EntriesIfDirExists
from trashcli.fslib.protocols.path_exists import PathExists


class DirReaderFs(
    EntriesIfDirExists,
    PathExists,
    Protocol,
):
    @abstractmethod
    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError
