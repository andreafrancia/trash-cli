import os
from abc import abstractmethod
from typing import Optional

from trashcli.compat import Protocol


def remove_or_rmtree(fs, path):  # type: (_RemoveOrRmtreeFs, str) -> None
    if fs.path_lexists(path):
        try:
            fs.remove(path)
        except:
            return fs.shutil_rmtree(path)


class _RemoveOrRmtreeFs(Protocol):
    @abstractmethod
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    @abstractmethod
    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    @abstractmethod
    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError


def remove_file2(fs,  # type: _RemoveFile2Fs
                 path,  # type: str
                 base=None,  # type: Optional[str]
                 ):  # type: (...) -> None
    """No symlink below base is followed. By default base is the parent."""
    fs.remove_below(base or os.path.dirname(path), path)


class _RemoveFile2Fs(Protocol):
    def remove_below(self, base, path):  # type: (str, str) -> None
        raise NotImplementedError


def remove_file_if_exists(fs,  # type: _RemoveFileIfExistsFs
                          path,  # type: str
                          base=None,  # type: Optional[str]
                          ):  # type: (...) -> None
    if fs.path_lexists(path):
        remove_file2(fs, path, base)


class _RemoveFileIfExistsFs(Protocol):
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove_below(self, base, path):  # type: (str, str) -> None
        raise NotImplementedError
