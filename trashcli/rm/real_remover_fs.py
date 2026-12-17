from trashcli.fslib.fs_remove_file_if_exists import FsRemoveFileIfExists
from trashcli.fslib.protocols.fs import Fs
from trashcli.fslib.protocols.remove_file_if_exists import RemoveFileIfExists


class RealRemoverFs(RemoveFileIfExists):
    def __init__(self, fs):  # type: (Fs) -> None
        self.fs = fs

    def remove_file_if_exists(self, path):
        FsRemoveFileIfExists(self.fs).remove_file_if_exists(path)
