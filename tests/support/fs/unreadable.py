from tests.support.fs.permissions import perms_to_int
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import List, Iterable, Union

from tests.support.dirs.my_path import MyPath
from tests.support.fixtures import make_fixture
from trashcli.fslib.protocols.fs import Fs


class Unreadable:
    """Keeps track of the permission changes made by a test, so they can be
    undone before the temp dir is cleaned up.

    It is a simple implementation, only meant to help the tests: make_readable
    restores the paths in reverse order, so it works when the children are
    changed before their parent. Changing a path inside a directory that is
    already unreadable is not supported (the chmod fails).
    """

    def __init__(self, fs, temp_dir):  # type: (Fs, MyPath) -> None
        self.fs = fs
        self.temp_dir = temp_dir
        self._unreadable = []  # type: List[str]

    def chmod(self, path, mode):  # type: (str, Union[str, int]) -> None
        self._raise_on_symlink(path)
        self._unreadable.append(path)
        mode_bits = mode if isinstance(mode, int) else perms_to_int(mode)
        self.fs.chmod(path, mode_bits)

    def make_unreadable(self, path):  # type: (str) -> None
        self.chmod(path, 0o000)

    def make_readable(self,  # type: Unreadable
                      ):  # type: (...) -> None
        for path in reversed(self._unreadable):
            if not self.fs.path_lexists(path):
                continue  # no need to change permissions if already removed
            self._raise_on_symlink(path)
            # 0o700 and not the original mode: the goal is not to restore
            # the path as it was, but to let the temp dir clean-up remove it
            self.fs.chmod(path, 0o700)

    def _raise_on_symlink(self, path):
        if self.fs.is_symlink(path):
            raise self._symlink_are_not_supported(path)

    @classmethod
    def _symlink_are_not_supported(cls, path):
        return ValueError(
            "Symlinks are not supported by {}: {}".
            format(cls, path)
        )


def _unreadable(fs, temp_dir):  # type: (Fs, MyPath) -> Iterable[Unreadable]
    u = Unreadable(fs, temp_dir)
    yield u
    u.make_readable()


unreadable_fixture = make_fixture(_unreadable)
