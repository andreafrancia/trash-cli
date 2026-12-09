from abc import abstractmethod
from trashcli.compat import Protocol

def remove_or_rmtree(fs, path):  # type: (_Fs, str) -> None
    if fs.path_lexists(path):
        try:
            fs.remove(path)
        except:
            return fs.shutil_rmtree(path)

class _Fs(Protocol):
    @abstractmethod
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    @abstractmethod
    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    @abstractmethod
    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
