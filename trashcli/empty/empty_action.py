from typing import NamedTuple, List, Protocol

from trashcli.empty.clock import Clock
from trashcli.empty.console import Console
from trashcli.empty.delete_according_date import (
    DeleteAccordingDate,
)
from trashcli.empty.emptier import Emptier
from trashcli.empty.guard import Guard
from trashcli.empty.parse_reply import parse_reply
from trashcli.empty.prepare_output_message import prepare_output_message
from trashcli.empty.user import User
from trashcli.fslib.protocols.volumes_listing import VolumesListing
from trashcli.fslib.protocols.volume_of import VolumeOfFs
from trashcli.lib.environ import Environ
from trashcli.lib.my_input import RealInput
from trashcli.lib.trash_dir_reader import TrashDirReader
from trashcli.list.trash_dir_selector import TrashDirsSelector
from trashcli.trash_dirs_scanner import symlink_message
from trashcli.trash_dirs_scanner import trash_dir_found
from trashcli.trash_dirs_scanner import trash_dir_skipped_because_symlink


class EmptyActionArgs(
    NamedTuple('EmptyActionArgs', [
        ('user_specified_trash_dirs', List[str]),
        ('all_users', bool),
        ('interactive', bool),
        ('days', int),
        ('dry_run', bool),
        ('verbose', int),
        ('environ', Environ),
        ('uid', int),
    ])):
    pass


class EmptyAction:
    def __init__(self,
                 clock,  # type: Clock
                 fs,  # type: _Fs
                 volumes_listing,  # type: VolumesListing
                 volumes,  # type: VolumeOfFs
                 console,  # type: Console
                 ):  # type: (...) -> None
        self.console = console
        self.selector = TrashDirsSelector.make(volumes_listing, fs, volumes)
        trash_dir_reader = TrashDirReader(fs)
        delete_mode = DeleteAccordingDate(fs, clock)
        user = User(prepare_output_message, RealInput(), parse_reply)
        self.emptier = Emptier(delete_mode, trash_dir_reader, console, fs)
        self.guard = Guard(user)

    def run_action(self,
                   args,  # type: EmptyActionArgs
                   ):  # type: (...) -> None
        delete_pass = self.guard.ask_the_user(args.interactive,
                                              self._find_trash_dirs(args))
        if delete_pass.ok_to_empty:
            trash_dirs = delete_pass.trash_dirs
            if args.interactive:
                # a trash dir can be replaced while the question is open
                trash_dirs = (event for event in self._find_trash_dirs(args)
                              if event in delete_pass.trash_dirs
                              or event[0] != trash_dir_found)
            self.emptier.do_empty(self._report_symlinks(trash_dirs),
                                  args.environ,
                                  args.days, args.dry_run, args.verbose)

    def _find_trash_dirs(self, args):
        return self.selector.select(args.all_users,
                                    args.user_specified_trash_dirs,
                                    args.environ,
                                    args.uid)

    def _report_symlinks(self, trash_dirs):
        for event, trash_dir in trash_dirs:
            if event == trash_dir_skipped_because_symlink:
                self.console.print_error(symlink_message(trash_dir[0]))
            yield event, trash_dir


class _Fs(Protocol):
    def is_sticky_dir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def is_symlink(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def is_world_writable(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError

    def path_isdir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_exists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def read_file(self, path):
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
