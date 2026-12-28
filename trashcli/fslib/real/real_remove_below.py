import os
import shutil
import stat


class RealRemoveBelow:
    def remove_below(self, base, path):  # type: (str, str) -> None
        """Deletes a file or a dir. It follows no symlink below base."""
        if os.open not in getattr(os, 'supports_dir_fd', ()):
            return self._remove_by_path(path)  # Python older than 3.3
        # O_PATH needs no read permission, but not all systems have it
        flags = getattr(os, 'O_PATH', os.O_RDONLY) | os.O_DIRECTORY
        names = os.path.relpath(path, base).split(os.sep)
        parent = os.open(base, flags)
        try:
            for name in names[:-1]:
                child = self._open_real_dir(parent, name, flags)
                os.close(parent)
                parent = child
            self._remove_entry(parent, names[-1])
        finally:
            os.close(parent)

    def _remove_by_path(self, path):
        try:
            os.remove(path)
        except OSError:
            shutil.rmtree(path)

    def _remove_entry(self, parent, name):
        if not self._is_dir(parent, name):
            os.unlink(name, dir_fd=parent)
            return
        opened = [_OpenedDir(parent, name)]
        try:
            while opened:
                current = opened[-1]
                if not current.entries:
                    os.rmdir(current.name, dir_fd=current.parent)
                    os.close(opened.pop().fd)
                elif self._is_dir(current.fd, current.entries[-1]):
                    opened.append(
                        _OpenedDir(current.fd, current.entries.pop()))
                else:
                    os.unlink(current.entries.pop(), dir_fd=current.fd)
        finally:
            for not_removed in reversed(opened):
                not_removed.restore_and_close()

    def _open_real_dir(self, parent, name, flags):
        return os.open(name, flags | os.O_NOFOLLOW, dir_fd=parent)

    def _is_dir(self, parent, name):
        mode = os.stat(name, dir_fd=parent, follow_symlinks=False).st_mode
        return stat.S_ISDIR(mode)


class _OpenedDir:
    def __init__(self, parent, name):
        self.parent = parent
        self.name = name
        self.fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                          dir_fd=parent)
        self.mode = stat.S_IMODE(os.fstat(self.fd).st_mode)
        self.made_writable = self._make_writable()
        self.entries = os.listdir(self.fd)

    def _make_writable(self):
        if self.mode & stat.S_IRWXU == stat.S_IRWXU:
            return False
        try:
            os.fchmod(self.fd, self.mode | stat.S_IRWXU)
        except OSError:
            return False  # only the owner can change the permissions
        return True

    def restore_and_close(self):
        if self.made_writable:
            os.fchmod(self.fd, self.mode)
        os.close(self.fd)
