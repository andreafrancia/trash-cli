from trashcli.fslib.protocols.fs import Fs
from trashcli.fslib.protocols.remove_file_if_exists import RemoveFileIfExists
from trashcli.fslib.fs_remove_file2 import FsRemoveFile2
from trashcli.compat import Protocol


class FsRemoveFileIfExists(RemoveFileIfExists):
    def __init__(self, fs):  # type: (_Fs) -> None
        self.fs = fs

    def remove_file_if_exists(self, path):  # type: (str) -> None
        if self.fs.path_lexists(path):
            FsRemoveFile2(self.fs).remove_file2(path)


class _Fs(Protocol):
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
