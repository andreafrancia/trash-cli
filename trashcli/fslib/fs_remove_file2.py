from trashcli.fslib.protocols.remove_file2 import RemoveFile2
from trashcli.compat import Protocol
from trashcli.fslib.rm import remove_file2


class FsRemoveFile2(RemoveFile2):
    def __init__(self, fs):  # type: (_Fs) -> None
        self.fs = fs

    def remove_file2(self, path):  # type: (str) -> None
        remove_file2(self.fs, path)


class _Fs(Protocol):
    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
