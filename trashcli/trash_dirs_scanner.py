import os
from typing import Iterable
from trashcli.compat import Protocol

from trashcli.fslib.protocols.path_exists import PathExists
from trashcli.fslib.protocols.path_is_dir import PathIsDir
from trashcli.fslib.protocols.is_sticky_dir import IsStickyDir
from trashcli.fslib.protocols.is_sym_link import IsSymLink
from trashcli.fslib.protocols.is_world_writable import IsWorldWritable
from trashcli.fslib.protocols.volumes_listing import VolumesListing
from trashcli.lib.user_info_provider import UserInfoProvider


class MyEnum(str):
    def __repr__(self):
        return str(self)


trash_dir_found = MyEnum('trash_dir_found')
trash_dir_skipped_because_parent_not_sticky = \
    MyEnum('trash_dir_skipped_because_parent_not_sticky')
trash_dir_skipped_because_parent_is_symlink = \
    MyEnum('trash_dir_skipped_because_parent_is_symlink')
trash_dir_skipped_because_not_own = \
    MyEnum('trash_dir_skipped_because_not_own')

top_trash_dir_does_not_exist = MyEnum('top_trash_dir_does_not_exist')
top_trash_dir_invalid_because_not_sticky = \
    MyEnum('top_trash_dir_invalid_because_not_sticky')
top_trash_dir_invalid_because_parent_is_symlink = \
    MyEnum('top_trash_dir_invalid_because_parent_is_symlink')
top_trash_dir_valid = MyEnum('top_trash_dir_valid')

NOT_OWN_REASON = ("it, its info dir or its files dir is a symlink or belongs "
                  "to another user")


def skipped_because_not_own(trash_dir):  # type: (str) -> str
    return "TrashDir skipped because %s: %s" % (NOT_OWN_REASON, trash_dir)


class TrashDir(tuple):
    @property
    def path(self):
        return self[0]

    @property
    def volume(self):
        return self[1]

    def __new__(cls, path, volume):
        return tuple.__new__(TrashDir, (path, volume))

    def __repr__(self):
        return 'TrashDir(%r, %r)' % (self.path, self.volume)


class TopTrashDirRulesFs(Protocol):
    def get_owner(self, path):  # type: (str) -> int
        raise NotImplementedError
    def is_sticky_dir(self, path):  # type: (str) -> bool
        raise NotImplementedError
    def is_symlink(self, path):  # type: (str) -> bool
        raise NotImplementedError
    def is_world_writable(self, path):  # type: (str) -> bool
        raise NotImplementedError
    def path_isdir(self, path):  # type: (str) -> bool
        raise NotImplementedError
    def path_exists(self, path):  # type: (str) -> bool
        raise NotImplementedError
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError


class TopTrashDirRules:
    class Reader(PathExists, IsStickyDir, IsSymLink, Protocol):
        pass

    def __init__(self,
                 reader # type: TopTrashDirRulesFs
                 ):  # type: (...) -> None
        self.reader = reader

    def valid_to_be_read(self, path):
        parent_trashdir = os.path.dirname(path)
        if not self.reader.path_exists(path):
            return top_trash_dir_does_not_exist
        if not self.reader.is_sticky_dir(parent_trashdir):
            return top_trash_dir_invalid_because_not_sticky
        if self.reader.is_symlink(parent_trashdir):
            return top_trash_dir_invalid_because_parent_is_symlink
        else:
            return top_trash_dir_valid

    def is_own_trash_dir(self, trash_dir, uid):  # type: (str, int) -> bool
        """Tells if the trash dir really belongs to the user with this uid.

        The name of a trash dir on a drive is known. Another user can create it
        first, as a symlink or as a dir that he owns. Then trash-empty would
        delete files somewhere else or trash-put would give files to that user.
        A dir that does not exist yet is fine.
        """
        return all(self._is_own_or_missing(path, uid)
                   for path in (trash_dir,
                                os.path.join(trash_dir, 'info'),
                                os.path.join(trash_dir, 'files')))

    def _is_own_or_missing(self, path, uid):  # type: (str, int) -> bool
        if not self.reader.path_lexists(path):
            return True
        try:
            return (not self.reader.is_symlink(path) and
                    self.reader.get_owner(path) == uid)
        except OSError:
            return False  # it was deleted meanwhile


class TrashDirsScanner:
    def __init__(self,
                 user_info_provider,  # type: UserInfoProvider
                 volumes_listing,  # type: VolumesListing
                 top_trash_dir_rules,  # type: TopTrashDirRules
                 dir_checker,  # type: PathIsDir
                 ):
        self.user_info_provider = user_info_provider
        self.volumes_listing = volumes_listing  # type: VolumesListing
        self.top_trash_dir_rules = top_trash_dir_rules
        self.dir_checker = dir_checker

    def scan_trash_dirs(self, environ, uid):
        for user_info in self.user_info_provider.get_user_info(environ, uid):
            for path in user_info.home_trash_dir_paths:
                # only the own home trash is trusted without a check
                if user_info.uid == uid:
                    yield trash_dir_found, TrashDir(path, '/')
                else:
                    yield self._found_if_own(path, '/', user_info.uid)
            for volume in self.volumes_listing.list_volumes(environ):
                top_trash_dir_path = os.path.join(volume, '.Trash',
                                                  str(user_info.uid))
                result = self.top_trash_dir_rules.valid_to_be_read(
                    top_trash_dir_path)
                if result == top_trash_dir_valid:
                    yield self._found_if_own(top_trash_dir_path, volume,
                                             user_info.uid)
                elif result == top_trash_dir_invalid_because_not_sticky:
                    yield trash_dir_skipped_because_parent_not_sticky, (
                        top_trash_dir_path,)
                elif result == top_trash_dir_invalid_because_parent_is_symlink:
                    yield trash_dir_skipped_because_parent_is_symlink, (
                        top_trash_dir_path,)
                alt_top_trash_dir = os.path.join(volume,
                                                 '.Trash-%s' % user_info.uid)
                if self.dir_checker.path_isdir(alt_top_trash_dir):
                    yield self._found_if_own(alt_top_trash_dir, volume,
                                             user_info.uid)

    def _found_if_own(self, path, volume, uid):
        if self.top_trash_dir_rules.is_own_trash_dir(path, uid):
            return trash_dir_found, TrashDir(path, volume)
        return trash_dir_skipped_because_not_own, (path,)


def only_found(events, # type: Iterable[TrashDir]
               ):  # type: (...) -> Iterable[TrashDir]
    for event, args in events:
        if event == trash_dir_found:
            yield args
