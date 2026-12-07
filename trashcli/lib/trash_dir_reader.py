from __future__ import absolute_import
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Iterable

import os

from trashcli.fslib.protocols.dir_reader_fs import DirReaderFs


class TrashDirReader:

    def __init__(self,
                 fs,  # type: DirReaderFs
                 ):
        self.fs = fs

    def list_orphans(self, path):
        info_dir = os.path.join(path, 'info')
        files_dir = os.path.join(path, 'files')
        for entry in listdir_if_exists(self.fs, files_dir):
            trashinfo_path = os.path.join(info_dir, entry + '.trashinfo')
            file_path = os.path.join(files_dir, entry)
            if not self.fs.path_exists(trashinfo_path):
                yield file_path

    def list_trashinfo(self, path):
        info_dir = os.path.join(path, 'info')
        for entry in listdir_if_exists(self.fs, info_dir):
            if entry.endswith('.trashinfo'):
                yield os.path.join(info_dir, entry)


def listdir_if_exists(fs, path):
    # type: (DirReaderFs, str) -> Iterable[str]
    if fs.path_exists(path):
        for entry in fs.listdir(path):
            yield entry
