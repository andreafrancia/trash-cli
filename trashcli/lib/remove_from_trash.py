import errno
import os
import stat
from typing import Iterable, List, Tuple

from trashcli.compat import Protocol
from trashcli.fslib.rm import remove_file_if_exists
from trashcli.lib.environ import Environ
from trashcli.lib.trash_dirs import home_trash_dir_path_from_env

WRITE_AND_SEARCH = stat.S_IWUSR | stat.S_IXUSR


def remove_from_trash(fs, path, environ):
    # type: (RemoveFromTrashFs, str, Environ) -> None
    """Removes a trashed file or dir if it exists.

    Nothing can be removed from a dir without write permission, for example in
    the Go module cache. In the home trash such a dir gets the permission first.
    On a drive it does not, because other users could replace the dir meanwhile.
    """
    try:
        remove_file_if_exists(fs, path)
    except OSError as e:
        if e.errno == errno.EACCES and is_in_home_trash(path, environ):
            add_write_permission(fs, path)
            fs.shutil_rmtree(path)
        else:
            raise


def is_in_home_trash(path, environ):  # type: (str, Environ) -> bool
    trash_dir = os.path.dirname(os.path.dirname(path))
    return trash_dir in home_trash_dir_path_from_env(environ)


def add_write_permission(fs, top):  # type: (RemoveFromTrashFs, str) -> None
    for _, _, _, fd in fs.fwalk(top):
        mode = fs.fget_mod(fd)
        if mode & WRITE_AND_SEARCH != WRITE_AND_SEARCH:
            fs.fchmod(fd, mode | WRITE_AND_SEARCH)


class RemoveFromTrashFs(Protocol):
    def fchmod(self, fd, mode):  # type: (int, int) -> None
        raise NotImplementedError

    def fget_mod(self, fd):  # type: (int) -> int
        raise NotImplementedError

    def fwalk(self, top):
        # type: (str) -> Iterable[Tuple[str, List[str], List[str], int]]
        raise NotImplementedError

    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
