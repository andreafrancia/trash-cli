import errno
import os
from typing import Iterable

from tests.support.fakes.fake_volume_of import FakeVolumeOfFs
from tests.support.put.fake_fs.directory import Directory
from tests.support.put.fake_fs.directory import make_inode_dir
from tests.support.put.fake_fs.ent import Ent
from tests.support.put.fake_fs.file import File
from tests.support.put.fake_fs.inode import INode
from tests.support.put.fake_fs.inode import Stickiness
from tests.support.put.fake_fs.symlink import SymLink
from tests.support.put.fake_fs.fake_tempfile import FakeTempfile
from tests.support.put.format_mode import format_mode
from tests.support.put.my_file_not_found_error import MyFileNotFoundError
from trashcli.fslib.protocols.is_sticky_dir import IsStickyDir
from trashcli.fslib.protocols.is_sym_link import IsSymLink
from trashcli.put.check_cast import check_cast
from trashcli.fslib.protocols.dir_reader_fs import DirReaderFs
from trashcli.fslib.protocols.fs import Fs
from trashcli.fslib.protocols.remove_file_if_exists import RemoveFileIfExists
from trashcli.fslib.find_all import find_all
from trashcli.restore.fs.protocols.restore_fs import RestoreFs


def as_directory(ent):  # type: (Ent) -> Directory
    return check_cast(Directory, ent)


MAX_SYMLINKS_TO_FOLLOW = 40
STICKY_BIT = 0o1000


class FakeFs(FakeVolumeOfFs, Fs, DirReaderFs, IsStickyDir, IsSymLink, RestoreFs,
             RemoveFileIfExists):
    def __init__(self, cwd='/'):
        super(FakeFs, self).__init__()
        self.root_inode = make_inode_dir('/', 0o755, None)
        self.root = self.root_inode.directory()
        self.cwd = cwd
        self._finding_all = False
        self.tempfile = FakeTempfile(self)

    def touch(self, path):
        if not self.path_exists(path):
            self.write_file(path, '')

    def listdir(self, path):
        try:
            entity = self.get_entity_at(path)
        except MyFileNotFoundError:
            raise OSError(errno.ENOENT, "No such file or directory", path)
        if not isinstance(entity, Directory):
            raise OSError(errno.ENOTDIR, "Not a directory", path)
        return self.ls_aa(path)

    def mkdirs(self, path):  # type: (str) -> None
        self._make_dirs_if_missing(path, 0o755)

    def getcwd_as_realpath(self):  # type: () -> str
        return os.path.join('/', self.cwd)

    def list_mount_points(self):  # type: () -> Iterable[str]
        return self.volumes

    def ls_existing(self, paths):
        return [p for p in paths if self.path_exists(p)]

    def ls_aa(self, path):
        all_entries = self.ls_a(path)
        all_entries.remove(".")
        all_entries.remove("..")
        return all_entries

    def ls_a(self, path):
        directory = self.get_entity_at(path)
        return list(directory.entries())

    def mkdir(self, path, mode=0o755):
        dirname, basename = os.path.split(path)
        directory = self._get_parent_for_new_entry(dirname, path)
        directory.add_dir(basename, mode, path)

    def _get_parent_for_new_entry(self, dirname, path):
        # like the kernel does for mkdir() and symlink()
        try:
            parent = self.get_entity_at(dirname)
        except MyFileNotFoundError:
            raise OSError(errno.ENOENT, "No such file or directory", path)
        if not isinstance(parent, Directory):
            raise OSError(errno.ENOTDIR, "Not a directory", path)
        if os.path.basename(path) in parent.entries():
            raise OSError(errno.EEXIST, "File exists", path)
        return parent

    def get_entity_at(self, path):  # type: (str) -> Ent
        return self._lookup(path, follow_last_link=True).entity

    def _get_directory_at(self, path):
        return as_directory(self.get_entity_at(path))

    def _get_entry_at(self, path):  # type: (str) -> INode
        return self._lookup(path, follow_last_link=False)

    def _lookup(self,
                path,  # type: str
                follow_last_link,  # type: bool
                ):  # type: (...) -> INode
        """Finds the INode that path refers to, walking down from the root.

        This is the path resolution of the fake file system, the counterpart
        of what the kernel does for stat() and lstat().

        Symbolic links met in the intermediate components are always
        followed. The last component is followed only if follow_last_link is
        True (stat() semantic: exists, isdir, isfile, read, ...); otherwise
        the INode of the link itself is returned (lstat() semantic: islink,
        lexists, readlink, remove_file, ...).

        To follow a link the path is rewritten, replacing the components up to
        and including the link with its target (resolved against the link's
        directory if relative), and the walk restarts from the root. After
        MAX_SYMLINKS_TO_FOLLOW rewrites (e.g. a link pointing to itself) it
        gives up, like ELOOP.

        Raises MyFileNotFoundError if a component does not exist, which
        includes a dangling link that has to be followed.
        """
        path = self._join_cwd(path)
        for _ in range(MAX_SYMLINKS_TO_FOLLOW):
            components = self._components_for(path)
            inode = self.root_inode
            for index, component in enumerate(components):
                inode = inode.directory().get_entry(component, path, self)
                is_last = index == len(components) - 1
                if isinstance(inode.entity, SymLink) and (
                        follow_last_link or not is_last):
                    parent = '/' + '/'.join(components[:index])
                    rest = components[index + 1:]
                    path = os.path.normpath(
                        os.path.join(parent, inode.entity.dest, *rest))
                    break
            else:
                return inode
        raise MyFileNotFoundError(
            "too many levels of symbolic links: %s" % path)

    def makedirs(self, name, mode=0o777, exist_ok=False):
        # like os.makedirs(): the last dir must not exist, unless
        # exist_ok is True
        self._makedirs(name, mode, exist_ok=exist_ok)

    def _make_dirs_if_missing(self, path, mode):
        self._makedirs(path, mode, exist_ok=True)

    def _makedirs(self, name, mode, exist_ok):
        name = self._join_cwd(name)
        components = self._components_for(name)
        inode = self.root_inode
        for index, component in enumerate(components):
            if not isinstance(inode.entity, Directory):
                raise OSError(errno.ENOTDIR, "Not a directory", name)
            try:
                inode = inode.directory().get_entry(component, name, self)
            except MyFileNotFoundError:
                directory = inode.directory()
                directory.add_dir(component, mode, name)
                inode = directory.get_entry(component, name, self)
            else:
                if index == len(components) - 1:
                    if not (exist_ok and isinstance(inode.entity, Directory)):
                        raise OSError(errno.EEXIST, "File exists", name)

    def _join_cwd(self, path):
        return os.path.join(os.path.join("/", self.cwd), path)

    def _components_for(self, path):
        if path == '/':
            return []
        return path.split('/')[1:]

    def atomic_write(self, path, content):
        if self.path_exists(path):
            raise OSError("already exists: %s" % path)
        self.write_file(path, content)

    def read_file(self,
                  path,  # type: str
                  ):  # type: (...) -> str
        path = self._join_cwd(path)
        entity = self.get_entity_at(os.path.normpath(path))
        if isinstance(entity, File):
            content = entity.content
            if isinstance(content, bytes):
                content = content.decode('utf-8')
            return content
        raise IOError("Unable to read: %s" % path)

    def readlink(self, path):  # type: (str) -> str
        path = self._join_cwd(path)
        entity = self._get_entry_at(path).entity
        if isinstance(entity, SymLink):
            return entity.dest
        else:
            raise OSError(errno.EINVAL, "Invalid argument", path)

    def read_null(self, path):
        try:
            return self.get_entity_at(path).content
        except MyFileNotFoundError:
            return None

    def make_file_and_dirs(self, path, content=''):
        path = self._join_cwd(path)
        dirname, basename = os.path.split(path)
        self._make_dirs_if_missing(dirname, 0o755)
        self.write_file(path, content)

    def write_file(self,
                   path,  # type: str
                   content='',  # type: str
                   ):
        path = self._join_cwd(path)
        dirname, basename = os.path.split(path)
        directory = self._get_directory_at(dirname)
        directory.add_file(basename, content, path)

    def get_mod(self, path):
        # like os.lstat(), it does not follow the last symlink
        inode = self._lookup_or_enoent(path, follow_last_link=False)
        if inode.stickiness is Stickiness.sticky:
            return inode.mode | STICKY_BIT
        return inode.mode

    def _lookup_or_enoent(self, path, follow_last_link):  # type: (...) -> INode
        try:
            return self._lookup(path, follow_last_link=follow_last_link)
        except MyFileNotFoundError:
            raise MyFileNotFoundError(errno.ENOENT,
                                      "No such file or directory", path)

    def _find_entry(self, path):
        path = self._join_cwd(path)
        dirname, basename = os.path.split(path)
        directory = self.get_entity_at(dirname)
        return directory.get_entry(basename, path, self)

    def chmod(self, path, mode):
        # like os.chmod(), it follows symlinks
        inode = self._lookup_or_enoent(path, follow_last_link=True)
        inode.chmod(mode & ~STICKY_BIT)
        inode.stickiness = (Stickiness.sticky if mode & STICKY_BIT
                            else Stickiness.not_sticky)

    def path_isdir(self, path):  # type: (str) -> bool
        if self._is_stat_permission_denied(path, follow_last_link=True):
            return False
        try:
            entity = self.get_entity_at(path)
        except MyFileNotFoundError:
            return False
        return isinstance(entity, Directory)

    def path_exists(self, path):  # type: (str) -> bool
        if self._is_stat_permission_denied(path, follow_last_link=True):
            return False
        try:
            self.get_entity_at(path)
            return True
        except MyFileNotFoundError:
            return False

    def remove_file(self, path):
        # like RealFs.remove_file(), a missing path is ignored
        if self.path_lexists(path):
            self._remove_entry(path)

    def rmdir(self, path):  # type: (str) -> None
        """Like os.rmdir(): the dir must be empty"""
        inode = self._lookup_or_enoent(path, follow_last_link=False)
        if not isinstance(inode.entity, Directory):
            raise OSError(errno.ENOTDIR, "Not a directory", path)
        if set(inode.entity.entries()) != {".", ".."}:
            raise OSError(errno.ENOTEMPTY, "Directory not empty", path)
        self._require_can_unlink_from(os.path.dirname(path), path)
        self._remove_entry(path)

    def remove(self, path):  # type: (str) -> None
        # like os.remove(): files and symlinks only, a dir is an error
        inode = self._lookup_or_enoent(path, follow_last_link=False)
        if isinstance(inode.entity, Directory):
            raise OSError(errno.EISDIR, "Is a directory", path)
        self._require_can_unlink_from(os.path.dirname(path), path)
        self._remove_entry(path)

    def _require_can_unlink_from(self, dirname, path):
        # unlinking an entry needs write and search permissions on its dir
        inode = self._lookup_or_enoent(dirname, follow_last_link=True)
        if inode.mode & 0o300 != 0o300:
            raise OSError(errno.EACCES, "Permission denied", path)

    def shutil_rmtree(self, path):  # type: (str) -> None
        # like shutil.rmtree(): a dir only, not a symlink to a dir
        inode = self._lookup_or_enoent(path, follow_last_link=False)
        if isinstance(inode.entity, SymLink):
            raise OSError("Cannot call rmtree on a symbolic link")
        if not isinstance(inode.entity, Directory):
            raise OSError(errno.ENOTDIR, "Not a directory", path)
        self._rmtree_content(self._join_cwd(path), inode)
        self._require_can_unlink_from(os.path.dirname(path), path)
        self._remove_entry(path)

    def _rmtree_content(self, path, inode):
        # like shutil.rmtree(), it removes what it can before failing
        if inode.mode & 0o400 == 0:
            raise OSError(errno.EACCES, "Permission denied", path)
        directory = inode.directory()
        for name in [n for n in directory.entries() if n not in ('.', '..')]:
            child_path = os.path.join(path, name)
            child = directory.inode_of(name)
            if isinstance(child.entity, Directory):
                self._rmtree_content(child_path, child)
            if inode.mode & 0o300 != 0o300:
                raise OSError(errno.EACCES, "Permission denied", child_path)
            directory.remove(name)

    def _remove_entry(self, path):
        dirname, basename = os.path.split(path)
        directory = self.get_entity_at(dirname)
        directory.remove(basename)

    def remove_file2(self, path):
        self._remove_entry(path)

    def remove_file_if_exists(self, path):
        self.remove_file(path)

    def shutil_move(self, src, dst):  # type: (str, str) -> None
        basename, entry = self._pop_entry_from_dir(src)

        if self.path_exists(dst) and self.path_isdir(dst):
            dest_dir = self._get_directory_at(dst)
            dest_dir.add_entry(basename, entry)
        else:
            dest_dirname, dest_basename = os.path.split(dst)
            dest_dir = self._get_directory_at(dest_dirname)
            dest_dir.add_entry(dest_basename, entry)

    def _pop_entry_from_dir(self, path):
        dirname, basename = os.path.split(path)
        directory = self._get_directory_at(dirname)
        entry = directory.get_entry(basename, path, self)
        directory.remove(basename)
        return basename, entry

    def is_symlink(self, path):
        if self.is_lstat_permission_denied(path):
            return False
        try:
            entry = self._find_entry(path)
        except MyFileNotFoundError:
            return False
        else:
            return isinstance(entry.entity, SymLink)

    def symlink(self, src, dest):
        dest = os.path.join(self.cwd, dest)
        dirname, basename = os.path.split(dest)
        if dirname == '':
            raise OSError("only absolute dests are supported, got %s" % dest)
        directory = self._get_parent_for_new_entry(dirname, dest)
        directory.add_link(basename, src)

    def has_sticky_bit(self, path):
        # like os.stat(), it follows symlinks
        inode = self._lookup(path, follow_last_link=True)
        return inode.stickiness is Stickiness.sticky

    def set_sticky_bit(self, path):
        # like os.chmod(), it follows symlinks
        inode = self._lookup(path, follow_last_link=True)
        inode.stickiness = Stickiness.sticky

    def is_sticky_dir(self, path):  # type: (str) -> bool
        return self.path_isdir(path) and self.has_sticky_bit(path)

    def is_world_writable(self, path):  # type: (str) -> bool
        # like os.stat(), it follows symlinks: the mode of the link itself
        # (always 0o777) is not the one that matters
        try:
            return bool(self._lookup(path, follow_last_link=True).mode & 0o002)
        except MyFileNotFoundError:
            return False

    def realpath(self, path):
        """Like os.path.realpath(): resolves the symlinks and the dot
        components of the part of the path that exists, the rest is
        appended as it is."""
        pending = self._join_cwd(path).split('/')
        resolved = '/'
        followed = 0
        while pending:
            component = pending.pop(0)
            if component in ('', '.'):
                continue
            if component == '..':
                resolved = os.path.dirname(resolved)
                continue
            candidate = os.path.join(resolved, component)
            try:
                entity = self._get_entry_at(candidate).entity
            except (MyFileNotFoundError, TypeError):
                resolved = candidate
                continue
            if isinstance(entity, SymLink):
                followed += 1
                if followed > MAX_SYMLINKS_TO_FOLLOW:
                    return os.path.join(candidate, *pending)
                if entity.dest.startswith('/'):
                    resolved = '/'
                pending = entity.dest.split('/') + pending
            else:
                resolved = candidate
        return resolved

    def cd(self, path):
        self.cwd = path

    def path_isfile(self, path):
        if self._is_stat_permission_denied(path, follow_last_link=True):
            return False
        try:
            file = self.get_entity_at(path)
        except MyFileNotFoundError:
            return False
        return isinstance(file, File)

    def file_size(self, path):
        file = self.get_entity_at(path)
        return file.getsize()

    def is_accessible(self, path):
        return self.path_exists(path)

    def seems_to_have_delete_permissions(self, path):
        parent = os.path.dirname(self._join_cwd(path))
        mode = self.root_inode.mode if parent == '/' else self.get_mod(parent)
        return bool(mode & 0o200)

    def get_mod_s(self, path):
        mode = self.get_mod(path)
        return format_mode(mode)

    def walk_no_follow(self, top):
        names = self.listdir(top)

        dirs, nondirs = [], []
        for name in names:
            if self.path_isdir(os.path.join(top, name)):
                dirs.append(name)
            else:
                nondirs.append(name)

        yield top, dirs, nondirs
        for name in dirs:
            new_path = os.path.join(top, name)
            if not self.is_symlink(new_path):
                for x in self.walk_no_follow(new_path):
                    yield x

    def path_lexists(self, path):  # type: (str) -> bool
        if self.is_lstat_permission_denied(path):
            return False
        path = self._join_cwd(path)
        try:
            self._get_entry_at(path)
        except MyFileNotFoundError:
            return False
        else:
            return True

    def is_lstat_permission_denied(self, path):  # type: (str) -> bool
        return self._is_stat_permission_denied(path, follow_last_link=False)

    def _is_stat_permission_denied(self,
                                   path,  # type: str
                                   follow_last_link,  # type: bool
                                   ):  # type: (...) -> bool
        if not path:
            return False
        follow_last = follow_last_link or path.endswith('/')
        path = self._join_cwd(path)
        for _ in range(MAX_SYMLINKS_TO_FOLLOW):
            components = [c for c in path.split('/') if c]
            inode = self.root_inode
            for index, component in enumerate(components):
                if not isinstance(inode.entity, Directory):
                    return False
                if (inode.mode & 0o100) == 0:
                    return True
                try:
                    inode = inode.directory().get_entry(component, path, self)
                except MyFileNotFoundError:
                    return False
                is_last = index == len(components) - 1
                if isinstance(inode.entity, SymLink) and (
                        follow_last or not is_last):
                    parent = '/' + '/'.join(components[:index])
                    rest = components[index + 1:]
                    path = os.path.join(parent, inode.entity.dest, *rest)
                    break
            else:
                return False
        return False

    def find_all(self):
        """Lists the paths of everything in the fake file system.

        It is used by the tests and also by Directory.get_entry() to put the
        whole content of the fs in the message of MyFileNotFoundError, to ease
        debugging.

        That makes it re-entrant: walking the fs calls isdir() on every entry
        and, with a dangling symlink (or a loop of symlinks), isdir() does a
        lookup that fails. Building the message of that failure calls
        find_all() again, which walks the fs again, meets the same symlink,
        and so on until RecursionError.

        _finding_all is the guard against that: while a find_all() is running,
        the nested calls (the ones made to build an error message) return []
        instead of walking again. The error is raised all the same, isdir()
        catches it and returns False, and the outer walk goes on; the only
        difference is that such a message does not list the fs.
        The flag is reset in a finally, so a failing walk does not leave the
        guard on.
        """
        if self._finding_all:
            return []
        self._finding_all = True
        try:
            return find_all(self)
        finally:
            self._finding_all = False

    def mkdtemp(self, suffix='',
                prefix=FakeTempfile.template,
                dir=None):
        return self.tempfile.mkdtemp(suffix, prefix, dir)

    def gettempdir(self):
        return self.tempfile.gettempdir()
