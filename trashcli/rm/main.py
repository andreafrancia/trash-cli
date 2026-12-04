# Copyright (C) 2011-2021 Andrea Francia Bereguardo(PV) Italy
import os
import sys
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Iterable, List

from trashcli.fslib.real.real_entries_if_dir_exists import RealEntriesIfDirExists
from trashcli.fslib.protocols.fs import Fs
from trashcli.fslib.real.real_fs import RealFs
from trashcli.fslib.real.real_is_sym_link import RealIsSymLink
from trashcli.fslib.real.real_read_file import RealReadFile
from trashcli.fslib.real.real_volumes_listing import RealVolumesListing
from trashcli.fslib.real.real_is_world_writable import RealIsWorldWritable
from trashcli.rm.real_remover_fs import RealRemoverFs
from trashcli.rm.rm_cmd import RmCmd, RmFileSystemReader


def main():  # type: () -> int
    fs = RealFs()
    volumes_listing = RealVolumesListing()
    cmd = RmCmd(environ=os.environ,
                getuid=os.getuid,
                volumes_listing=volumes_listing,
                stderr=sys.stderr,
                file_reader=RealRmFileSystemReader(fs))

    cmd.run(sys.argv, os.getuid())

    return cmd.exit_code


class RealRmFileSystemReader(RmFileSystemReader,
                             RealIsSymLink,
                             RealIsWorldWritable,
                             RealReadFile,
                             RealRemoverFs,
                             ):
    def __init__(self, fs):  # type: (Fs) -> None
        RealRemoverFs.__init__(self, fs)

    def path_exists(self, path):  # type: (str) -> bool
        return self.fs.path_exists(path)

    def entries_if_dir_exists(self, path):  # type: (str) -> Iterable[str]
        return RealEntriesIfDirExists(self.fs).entries_if_dir_exists(path)

    def path_isdir(self, path):  # type: (str) -> bool
        return self.fs.path_isdir(path)

    def is_sticky_dir(self, path):  # type: (str) -> bool
        return self.fs.is_sticky_dir(path)

    def listdir(self, path):  # type: (str) -> List[str]
        return self.fs.listdir(path)
