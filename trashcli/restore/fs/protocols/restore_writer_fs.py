from typing import List

from trashcli.compat import Protocol


class RestoreWriterFs(Protocol):
    def is_symlink(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError

    def mkdirs(self, path):  # type: (str) -> None
        raise NotImplementedError

    def path_isdir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def rename(self, src, dst):  # type: (str, str) -> None
        raise NotImplementedError

    def shutil_move(self, src, dst):  # type: (str, str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
