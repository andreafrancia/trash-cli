import errno
import os
from typing import List, Tuple

from trashcli.fslib.protocols.fs import Fs


def clean_move(fs, src, dest):  # type: (Fs, str, str) -> None
    # a move either completes or leaves the source as it was
    if is_regular_dir(fs, src):
        move_dir(fs, src, dest)
    else:
        fs.shutil_move(src, dest)


def is_regular_dir(fs, path):  # type: (Fs, str) -> bool
    return fs.path_isdir(path) and not fs.is_symlink(path)


def move_dir(fs, src, dest):  # type: (Fs, str, str) -> None
    try:
        fs.rename(src, dest)
    except OSError as e:
        if not fs.listdir(src):
            # nothing can be lost by copying an empty dir
            fs.shutil_move(src, dest)
        elif e.errno == errno.EXDEV:
            copy_and_remove(fs, src, dest)
        else:
            raise


def copy_and_remove(fs, src, dest):  # type: (Fs, str, str) -> None
    # the cleanup below must only remove a copy made here
    if fs.path_lexists(dest):
        raise OSError(errno.EEXIST, os.strerror(errno.EEXIST), dest)
    try:
        fs.shutil_copytree(src, dest)
        holder = remove_step_by_step(fs, src)
    except EnvironmentError:
        remove_copy(fs, dest)
        raise
    fs.shutil_rmtree(holder)


def remove_step_by_step(fs, top):  # type: (Fs, str) -> str
    # entries go to a holder on the same file system, so every step can be undone
    holder = fs.mkdtemp(prefix='.trash-cli-', dir=os.path.dirname(top) or os.curdir)
    done = []  # type: List[Tuple[str, str]]
    try:
        for path in entries_bottom_up(fs, top):
            kept = os.path.join(holder, str(len(done)))
            fs.rename(path, kept)
            done.append((path, kept))
    except OSError:
        for path, kept in reversed(done):
            fs.rename(kept, path)
        fs.rmdir(holder)
        raise
    return holder


def entries_bottom_up(fs, top):  # type: (Fs, str) -> List[str]
    # a walk lists each dir before its entries
    entries = [top]
    for root, dirs, files in fs.walk_no_follow(top):
        entries.extend(os.path.join(root, name) for name in dirs + files)
    return list(reversed(entries))


def remove_copy(fs, copy):  # type: (Fs, str) -> None
    if fs.path_lexists(copy):
        # the copy keeps the modes of the source, so its dirs may be read-only
        for root, dirs, files in fs.walk_no_follow(copy):
            fs.chmod(root, 0o700)
        fs.shutil_rmtree(copy)
