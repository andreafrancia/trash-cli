from trashcli.fslib.fs_remove_file_if_exists import FsRemoveFileIfExists
from trashcli.fslib.protocols.remove_file2 import RemoveFile2
from trashcli.fslib.protocols.remove_file_if_exists import RemoveFileIfExists
from trashcli.fslib.fs_remove_file2 import FsRemoveFile2
from trashcli.compat import Protocol


class ExistingFileRemover(RemoveFileIfExists, RemoveFile2):
    def __init__(self, fs):  # type: (_Fs) -> None
        self.fs = fs

    def remove_file2(self, path):  # type: (str) -> None
        FsRemoveFile2(self.fs).remove_file2(path)

    def remove_file_if_exists(self, path):  # type: (str) -> None
        FsRemoveFileIfExists(self.fs).remove_file_if_exists(path)


class _Fs(Protocol):
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
