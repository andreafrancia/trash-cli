from trashcli.compat import Protocol
from trashcli.compat import TYPE_CHECKING
from trashcli.lib.remove_from_trash import RemoveFromTrashFs

if TYPE_CHECKING:
    from typing import List

class EmptyFs(RemoveFromTrashFs, Protocol):
    def get_owner(self, path):  # type: (str) -> int
        raise NotImplementedError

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

    def read_file(self, path):
        raise NotImplementedError
