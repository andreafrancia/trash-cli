import os
import shutil
import stat
import tempfile
from typing import Iterable, Optional

from trashcli.fslib.real.real_is_world_writable import RealIsWorldWritable
from trashcli.fslib.real.real_move import RealShUtilMove
from trashcli.fslib.real.real_atomic_write import RealAtomicWrite
from trashcli.fslib.real.real_read_file import RealReadFile
from trashcli.fslib.real.real_volume_of import RealVolumeOfFs
from trashcli.fslib.real.real_write_file import RealWriteFile
from trashcli.fslib.real.real_mk_dirs import RealMkDirs
from trashcli.fstab.real.real_mount_point_list_fs import RealMountPointListFs
from trashcli.fslib.protocols.fs import Fs
from trashcli.restore.fs.real.real_path_reader_fs import RealPathReaderFs
from trashcli.restore.fs.real.real_read_cwd_fs import RealReadCwdFs


class RealFs(Fs):

    def __init__(self):
        super(RealFs, self).__init__()

    def readlink(self, path):  # type: (str) -> str
        return os.readlink(path)

    def symlink(self, src, dest):  # type: (str, str) -> None
        os.symlink(src, dest)

    def touch(self, path):  # type: (str) -> None
        with open(path, 'a'):
            import os
            os.utime(path, None)

    def volume_of(self, path):  # type: (str) -> str
        return RealVolumeOfFs().volume_of(path)

    def atomic_write(self, path, content):
        RealAtomicWrite().atomic_write(path, content)

    def chmod(self, path, mode):
        os.chmod(path, mode)

    def path_isfile(self, path):
        return os.path.isfile(path)

    def file_size(self, path):
        return os.path.getsize(path)

    def walk_no_follow(self, top):
        try:
            import scandir  # type: ignore
            walk = scandir.walk
        except ImportError:
            walk = os.walk

        return walk(top, followlinks=False)

    def makedirs(self, name, mode=0o777, exist_ok=False):
        """
        Implements os.makedirs as is avaiable in python 2.3, but it works even
        in previous python
        """
        try:
            # try using os.makedirs with exist_ok
            os.makedirs(name, mode=mode, exist_ok=exist_ok)
            return
        except TypeError:
            # os.makedirs does not accept exist_ok
            pass

        # emulate os.makedirs with exist_ok on previous Pythons
        try:
            os.makedirs(name, mode=mode)
        except OSError as e:
            import errno
            if not (exist_ok and e.errno == errno.EEXIST and os.path.isdir(
                    name)):
                raise

    def mkdir(self, path, mode=0o777):
        os.mkdir(path, mode)

    def mkdirs(self, path):  # type: (str) -> None
        RealMkDirs().mkdirs(path)

    def mkdir_with_mode(self, path, mode):
        os.mkdir(path, mode)

    def shutil_move(self, src, dst):  # type: (str, str) -> None
        return RealShUtilMove().shutil_move(src, dst)

    def remove(self, path):  # type: (str) -> None
        os.remove(path)

    def shutil_rmtree(self, path):  # type: (str) -> None
        shutil.rmtree(path)

    def is_symlink(self, path):
        return os.path.islink(path)

    def has_sticky_bit(self, path):
        return (os.stat(path).st_mode & stat.S_ISVTX) == stat.S_ISVTX

    def is_sticky_dir(self, path):  # type: (str) -> bool
        return os.path.isdir(path) and self.has_sticky_bit(path)

    def is_world_writable(self, path):  # type: (str) -> bool
        return RealIsWorldWritable().is_world_writable(path)

    def realpath(self, path):
        return os.path.realpath(path)

    def is_accessible(self, path):
        return os.access(path, os.F_OK)

    def seems_to_have_delete_permissions(self, path):
        # a file can be deleted only if its parent directory allows writing and searching
        parent = os.path.realpath(os.path.dirname(path) or os.curdir)
        return os.access(parent, os.W_OK | os.X_OK)

    def get_mod(self, path):
        return stat.S_IMODE(os.lstat(path).st_mode)

    def get_owner(self, path):  # type: (str) -> int
        return os.lstat(path).st_uid

    def fwalk(self, top):
        if not hasattr(os, 'fwalk'):
            return iter(())  # before Python 3.3 and in some macOS builds
        return os.fwalk(top)

    def fget_mod(self, fd):  # type: (int) -> int
        return stat.S_IMODE(os.fstat(fd).st_mode)

    def fchmod(self, fd, mode):  # type: (int, int) -> None
        os.fchmod(fd, mode)

    def listdir(self, path):
        return os.listdir(path)

    def read_file(self, path):  # type: (str) -> str
        return RealReadFile().read_file(path)

    def write_file(self, path, content):
        return RealWriteFile().write_file(path, content)

    def path_exists(self, path):  # type: (str) -> bool
        return RealPathReaderFs().path_exists(path)

    def path_lexists(self, path):  # type: (str) -> bool
        return RealPathReaderFs().path_lexists(path)

    def path_isdir(self, path):  # type: (str) -> bool
        return RealPathReaderFs().path_isdir(path)

    def getcwd_as_realpath(self):  # type: () -> str
        return RealReadCwdFs().getcwd_as_realpath()

    def list_mount_points(self):  # type: () -> Iterable[str]
        return RealMountPointListFs().list_mount_points()

    def rmdir(self, path):  # type: (str) -> None
        return os.rmdir(path)

    def mkdtemp(
            self,
            suffix="",  # type: Optional[str]
            prefix=tempfile.template,  # type: Optional[str]
            dir=None  # type: Optional[str]
    ):
        return tempfile.mkdtemp(
            suffix if suffix is not None else "",
            prefix if prefix is not None else tempfile.template,
            dir)

    def gettempdir(self):
        return tempfile.gettempdir()
