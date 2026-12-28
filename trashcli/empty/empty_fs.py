from trashcli.compat import Protocol
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import List

class EmptyFs(Protocol):
    def is_sticky_dir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def is_symlink(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def is_world_writable(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError

    def path_exists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_isdir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def read_file(self, path):
        raise NotImplementedError

    def remove_below(self, base, path):  # type: (str, str) -> None
        raise NotImplementedError
