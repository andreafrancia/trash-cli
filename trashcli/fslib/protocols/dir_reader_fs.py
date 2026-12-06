from __future__ import absolute_import

from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import List
from abc import abstractmethod

from trashcli.compat import Protocol

from trashcli.fslib.protocols.path_exists import PathExists


class DirReaderFs(
    PathExists,
    Protocol,
):
    @abstractmethod
    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError
