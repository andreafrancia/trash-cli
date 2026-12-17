# Copyright (C) 2011-2021 Andrea Francia Bereguardo(PV) Italy
import os
import sys

from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import List

from trashcli.fslib.protocols.fs import Fs
from trashcli.fslib.real.real_fs import RealFs
from trashcli.fslib.real.real_volumes_listing import RealVolumesListing
from trashcli.rm.rm_cmd import RmCmd, RmFileSystemReader
from trashcli.fslib.fs_remove_file_if_exists import FsRemoveFileIfExists
from trashcli.fslib.fs_remove_file2 import FsRemoveFile2


def main():  # type: () -> int
    fs = RealFs()
    volumes_listing = RealVolumesListing()
    cmd = RmCmd(environ=os.environ,
                getuid=os.getuid,
                volumes_listing=volumes_listing,
                stderr=sys.stderr,
                file_reader=RmFileSystemReaderImpl(fs))

    cmd.run(sys.argv, os.getuid())

    return cmd.exit_code


class RmFileSystemReaderImpl(RmFileSystemReader):
    def __init__(self, fs):  # type: (Fs) -> None
        self.fs = fs

    def is_sticky_dir(self, path):  # type: (str) -> bool
        return self.fs.is_sticky_dir(path)

    def is_symlink(self, path):  # type: (str) -> bool
        return self.fs.is_symlink(path)

    def is_world_writable(self, path):  # type: (str) -> bool
        return self.fs.is_world_writable(path)

    def listdir(self, path):  # type: (str) -> List[str]
        return self.fs.listdir(path)

    def path_exists(self, path):  # type: (str) -> bool
        return self.fs.path_exists(path)

    def path_isdir(self, path):  # type: (str) -> bool
        return self.fs.path_isdir(path)

    def read_file(self, path):  # type: (str) -> str
        return self.fs.read_file(path)

    def remove(self, path):  # type: (str) -> None
        return self.fs.remove(path)

    def remove_file2(self, path):  # type: (str) -> None
        return FsRemoveFile2(self.fs).remove_file2(path)

    def remove_file_if_exists(self, path):  # type: (str) -> None
        return FsRemoveFileIfExists(self.fs).remove_file_if_exists(path)

    def shutil_rmtree(self, path):  # type: (str) -> None
        return self.fs.shutil_rmtree(path)
