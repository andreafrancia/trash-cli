# Copyright (C) 2011-2021 Andrea Francia Bereguardo(PV) Italy
from trashcli.fslib import rm
from trashcli.lib.environ import Environ
from trashcli.lib.path_of_backup_copy import path_of_backup_copy
from trashcli.lib.remove_from_trash import (
    RemoveFromTrashFs, remove_from_trash)


class CleanableTrashcan:
    def __init__(self,
                 fs,  # type: RemoveFromTrashFs
                 environ,  # type: Environ
                 ):
        self.fs = fs
        self.environ = environ

    def delete_trash_info_and_backup_copy(self, trash_info_path):
        backup_copy = path_of_backup_copy(trash_info_path)
        remove_from_trash(self.fs, backup_copy, self.environ)
        rm.remove_file2(self.fs, trash_info_path)
