from typing import List, Iterable

from trashcli.compat import Protocol

class RestoreFs(Protocol):

    def getcwd_as_realpath(self):  # type: () -> str
        raise NotImplementedError

    def is_sticky_dir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def is_symlink(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def is_world_writable(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError

    def list_mount_points(self):  # type: () -> Iterable[str]
        raise NotImplementedError

    def mkdirs(self, path):  # type: (str) -> None
        raise NotImplementedError

    def path_exists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_isdir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def read_file(self, path):  # type: (str) -> str
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def rename(self, src, dst):  # type: (str, str) -> None
        raise NotImplementedError

    def shutil_move(self, src, dst):  # type: (str, str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError

    def volume_of(self, path):  # type: (str) -> str
        raise NotImplementedError

