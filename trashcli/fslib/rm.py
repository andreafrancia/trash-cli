from abc import abstractmethod
from trashcli.compat import Protocol


def remove_or_rmtree(fs, path):  # type: (_RemoveOrRmtreeFs, str) -> None
    if fs.path_lexists(path):
        try:
            fs.remove(path)
        except:
            return fs.shutil_rmtree(path)


class _RemoveOrRmtreeFs(Protocol):
    @abstractmethod
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    @abstractmethod
    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    @abstractmethod
    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError


def remove_file2(fs, path):  # type: (_RemoveFile2Fs, str) -> None
    try:
        fs.remove(path)
    except OSError:
        fs.shutil_rmtree(path)


class _RemoveFile2Fs(Protocol):
    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError

def remove_file_if_exists(fs, path):  # type: (_RemoveFileIfExistsFs, str) -> None
    if fs.path_lexists(path):
        remove_file2(fs, path)

class _RemoveFileIfExistsFs(Protocol):
    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
