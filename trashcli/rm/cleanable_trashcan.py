# Copyright (C) 2011-2021 Andrea Francia Bereguardo(PV) Italy
from abc import abstractmethod

from trashcli.compat import Protocol
from trashcli.lib.path_of_backup_copy import path_of_backup_copy


class _RemoverFs(Protocol):
    def remove_file2(self, path):  # type: (str) -> None
        raise NotImplementedError()

    def remove_file_if_exists(self, path):  # type: (str) -> None
        raise NotImplementedError()

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError


class CleanableTrashcan:
    def __init__(self,
                 fs,  # type: _RemoverFs
                 ):
        self.fs = fs

    def delete_trash_info_and_backup_copy(self, trash_info_path):
        backup_copy = path_of_backup_copy(trash_info_path)
        self.fs.remove_file_if_exists(backup_copy)
        self.fs.remove_file2(trash_info_path)
