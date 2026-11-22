import os

import pytest

from tests.support.dirs.my_path import MyPath
from tests.support.dirs.support_fs import SupportFs
from tests.support.fixtures import make_fixture
from tests.support.put.fake_fs.fake_fs import FakeFs
from trashcli.fslib.protocols.fs import Fs
from trashcli.fslib.real.real_fs import RealFs

from trashcli.fslib.fs_remove_file2 import FsRemoveFile2


class FsFixture:
    def __init__(self, fs):  # type: (Fs) -> None
        self.fs = fs

    def mkdir_p(self, path):
        self.fs.makedirs(path, exist_ok=True)

    def make_empty_dir(self, path):
        self.fs.mkdir(path)
        self.check_empty_dir(path)

    def remove_file2(self, path):
        FsRemoveFile2(self.fs).remove_file2(path)

    def does_not_exist(self, path):
        assert not self.fs.path_exists(path)

    def is_a_symlink_to_a_dir(self, path):
        dest = "%s-dest" % path
        self.fs.mkdir(dest)
        rel_dest = os.path.basename(dest)
        self.fs.symlink(rel_dest, path)

    def make_parent_for(self, path):
        parent = os.path.dirname(self.fs.realpath(path))
        self.make_dirs(parent)

    def make_unreadable_file(self, path):
        self.make_file(path, '')
        self.fs.chmod(path, 0)

    def set_sticky_bit(self, path):
        import stat
        self.fs.chmod(path, self.fs.get_mod(path) | stat.S_ISVTX)

    def unset_sticky_bit(self, path):
        import stat
        self.fs.chmod(path, self.fs.get_mod(path) & ~ stat.S_ISVTX)

    def make_proper_top_trash_dir(self, path):
        self.make_dirs(path)
        self.set_sticky_bit(path)

    def check_empty_dir(self, path):
        assert self.fs.path_isdir(path)
        assert [] == sorted(self.fs.listdir(path))

    def make_unsticky_dir(self, path):
        self.fs.mkdir(path)
        self.unset_sticky_bit(path)

    def make_sticky_dir(self, path):
        self.fs.mkdir(path)
        self.set_sticky_bit(path)

    def make_readable(self, path):
        self.fs.chmod(path, 0o700)

    def make_unreadable_dir(self, path):
        self.fs.mkdirs(path)
        self.fs.chmod(path, 0o300)

    def make_dirs(self, path):
        if not self.fs.path_isdir(path):
            self.fs.makedirs(path, 0o777)
        assert self.fs.path_isdir(path)

    def require_empty_dir(self, path):
        if self.fs.path_exists(path):
            self.fs.remove_file(path)
        self.make_dirs(path)
        self.check_empty_dir(path)

    def make_empty_file(self, path):
        self.make_file(path, '')

    def make_file(self, filename, contents=''):
        self.make_parent_for(filename)
        self.fs.write_file(filename, contents)


def _real_fs():
    return RealFs()


def _fake_fs():
    return FakeFs()


real_fs_fixture = make_fixture(_real_fs, scope='function')
fake_fs_fixture = make_fixture(_fake_fs, scope='function')
fake_fs_fixture_class = make_fixture(_fake_fs, scope='class')
real_fs_fixture_class = make_fixture(_real_fs, scope='class')


@pytest.fixture
def fsx_fixture(fs):
    return FsFixture(fs)


@pytest.fixture
def support_fs_fixture(fs,  # type: Fs
                       temp_dir  # type: MyPath
                       ):  # type: (...) -> SupportFs
    return SupportFs(fs, temp_dir)
