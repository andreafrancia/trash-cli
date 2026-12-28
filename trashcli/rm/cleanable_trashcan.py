# Copyright (C) 2011-2021 Andrea Francia Bereguardo(PV) Italy
from trashcli.compat import Protocol
from trashcli.fslib import rm
from trashcli.lib.path_of_backup_copy import path_of_backup_copy


class _RemoverFs(Protocol):
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove_below(self, base, path):  # type: (str, str) -> None
        raise NotImplementedError


class CleanableTrashcan:
    def __init__(self,
                 fs,  # type: _RemoverFs
                 ):
        self.fs = fs

    def delete_trash_info_and_backup_copy(self, trash_info_path, base=None):
        backup_copy = path_of_backup_copy(trash_info_path)
        rm.remove_file_if_exists(self.fs, backup_copy, base)
        rm.remove_file2(self.fs, trash_info_path, base)
