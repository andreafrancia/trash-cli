# Copyright (C) 2011-2021 Andrea Francia Bereguardo(PV) Italy
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Callable, IO

from trashcli.compat import Protocol

from trashcli.fslib.protocols.read_file import ReadFile
from trashcli.fslib.protocols.dir_reader_fs import DirReaderFs
from trashcli.fslib.protocols.volumes_listing import VolumesListing
from trashcli.lib.environ import Environ
from trashcli.lib.single_user_info_provider import SingleUserInfoProvider
from trashcli.rm.cleanable_trashcan import CleanableTrashcan
from trashcli.rm.filter import Filter
from trashcli.rm.list_trashinfo import ListTrashinfos
from trashcli.trash_dirs_scanner import TrashDirsScanner, TopTrashDirRules, \
    trash_dir_found, trash_dir_skipped_because_symlink, TopTrashDirRulesFs, \
    symlink_message


class RmFileSystemReader(ReadFile,
                         DirReaderFs,
                         TopTrashDirRulesFs,
                         Protocol):
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError


class RmCmd:
    def __init__(self,
                 environ,  # type: Environ
                 getuid,  # type: Callable[[], int]
                 volumes_listing,  # type: VolumesListing
                 stderr,  # type: IO[str]
                 file_reader,  # type: RmFileSystemReader
                 ):
        self.environ = environ
        self.getuid = getuid
        self.volumes_listing = volumes_listing
        self.stderr = stderr
        self.file_reader = file_reader

    def run(self, argv, uid):  # type: (list, int) -> None
        args = argv[1:]
        self.exit_code = 0

        if not args:
            self.print_err('Usage:\n'
                           '    trash-rm PATTERN\n'
                           '\n'
                           'Please specify PATTERN.\n'
                           'trash-rm uses fnmatch.fnmatchcase to match patterns, see https://docs.python.org/3/library/fnmatch.html for more details.')
            self.exit_code = 8
            return

        trashcan = CleanableTrashcan(self.file_reader)
        cmd = Filter(args[0])

        listing = ListTrashinfos.make(self.file_reader, self.file_reader)

        user_info_provider = SingleUserInfoProvider()
        scanner = TrashDirsScanner(user_info_provider,
                                   self.volumes_listing,
                                   TopTrashDirRules(self.file_reader),
                                   self.file_reader)

        for event, args in scanner.scan_trash_dirs(self.environ, uid):
            if event == trash_dir_found:
                path, volume = args
                for type, arg in listing.list_from_volume_trashdir(path,
                                                                   volume):
                    if type == 'unable_to_parse_path':
                        self.unable_to_parse_path(arg)
                    elif type == 'trashed_file':
                        original_location, info_file = arg
                        if cmd.matches(original_location):
                            trashcan.delete_trash_info_and_backup_copy(
                                info_file)
            elif event == trash_dir_skipped_because_symlink:
                self.report_error(symlink_message(args[0]))

    def unable_to_parse_path(self, trashinfo):  # type: (str) -> None
        self.report_error('{}: unable to parse \'Path\''.format(trashinfo))

    def report_error(self, error_msg):  # type: (str) -> None
        self.print_err('trash-rm: {}'.format(error_msg))

    def print_err(self, msg):  # type: (str) -> None
        self.stderr.write(msg + '\n')
