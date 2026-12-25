import errno

from trashcli.fslib.protocols.fs import Fs


def clean_move(fs, src, dest):  # type: (Fs, str, str) -> None
    # a failed rename changes nothing, a copy can stop halfway and lose files
    try:
        fs.rename(src, dest)
    except OSError as e:
        if e.errno == errno.EXDEV or is_empty_dir(fs, src):
            # copying is needed across file systems and is safe for an empty dir
            fs.shutil_move(src, dest)
        else:
            raise


def is_empty_dir(fs, path):  # type: (Fs, str) -> bool
    return fs.path_isdir(path) and fs.listdir(path) == []
