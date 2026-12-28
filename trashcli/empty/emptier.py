# Copyright (C) 2022 Andrea Francia Bereguardo(PV) Italy
from typing import Iterable, Optional, Tuple

from trashcli.compat import Protocol
from trashcli.empty.console import Console
from trashcli.empty.delete_according_date import DeleteAccordingDate
from trashcli.fslib import rm
from trashcli.lib.environ import Environ
from trashcli.lib.path_of_backup_copy import path_of_backup_copy
from trashcli.lib.trash_dir_reader import TrashDirReader
from trashcli.trash_dirs_scanner import TrashDir, only_found


class Emptier:
    def __init__(self,
                 delete_mode,  # type: DeleteAccordingDate
                 trash_dir_reader,  # type: TrashDirReader
                 console,  # type: Console
                 fs,  # type: _Fs
                 ):  # type: (...) -> None
        self.console = console
        self.delete_mode = delete_mode
        self.trash_dir_reader = trash_dir_reader
        self.fs = fs

    def do_empty(self,
                 trash_dirs,  # type: Iterable[TrashDir]
                 environ,  # type: Environ
                 parsed_days,  # type: int
                 dry_run,  # type: bool
                 verbose,  # type: int
                 ):  # type: (...) -> None
        for path, base in self.files_to_delete(trash_dirs, environ,
                                               parsed_days):
            if dry_run:
                self.console.print_dry_run(path)
            else:
                if verbose:
                    self.console.print_removing(path)
                try:
                    rm.remove_file_if_exists(self.fs, path, base)
                except OSError:
                    self.console.print_cannot_remove_error(path)

    def files_to_delete(self,
                        trash_dirs,  # type: Iterable[TrashDir]
                        environ,  # type: Environ
                        parsed_days,  # type: int
                        ):  # type: (...) -> Iterable[Tuple[str, Optional[str]]]
        for trash_dir in only_found(trash_dirs):  # type: TrashDir
            for trash_info_path in self.trash_dir_reader.list_trashinfo(
                    trash_dir.path):
                if self.delete_mode.ok_to_delete(trash_info_path, environ,
                                                 parsed_days):
                    yield (path_of_backup_copy(trash_info_path),
                           trash_dir.base)
                    yield trash_info_path, trash_dir.base
            for orphan in self.trash_dir_reader.list_orphans(
                    trash_dir.path):
                yield orphan, trash_dir.base


class _Fs(Protocol):
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove_below(self, base, path):  # type: (str, str) -> None
        raise NotImplementedError
