import errno
from typing import List

from trashcli.compat import Protocol


def clean_move(fs, src, dest):  # type: (_Fs, str, str) -> None
    """Renames src to dest, because a failed rename changes nothing.

    shutil_move() copies and then deletes, which can lose files if it fails.
    It is only used for a dir with files if dest is on another volume. An
    empty dir without write permission cannot be renamed into another dir but
    it can be copied and has no files to lose.
    """
    try:
        fs.rename(src, dest)
    except OSError as e:
        if e.errno == errno.EXDEV or not is_dir_with_files(fs, src):
            fs.shutil_move(src, dest)
        else:
            raise


def is_dir_with_files(fs, path):  # type: (_Fs, str) -> bool
    return (fs.path_isdir(path) and not fs.is_symlink(path) and
            fs.listdir(path) != [])


class _Fs(Protocol):
    def rename(self, src, dst):  # type: (str, str) -> None
        raise NotImplementedError

    def shutil_move(self, src, dst):  # type: (str, str) -> None
        raise NotImplementedError

    def is_symlink(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def path_isdir(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def listdir(self, path):  # type: (str) -> List[str]
        raise NotImplementedError
