import errno

import pytest

from tests.support.put.fake_fs.fake_fs import FakeFs
from trashcli.trash_dirs_scanner import TopTrashDirRules

for_every_dir = pytest.mark.parametrize('path', ['/vol/.Trash-123',
                                                 '/vol/.Trash-123/info',
                                                 '/vol/.Trash-123/files'])


class TestIsOwnTrashDir:
    def setup_method(self):
        self.fs = FakeFs()
        self.fs.mkdirs('/vol/.Trash-123/info')
        self.fs.mkdirs('/vol/.Trash-123/files')

    def is_own(self):
        return TopTrashDirRules(self.fs).is_own_trash_dir('/vol/.Trash-123',
                                                          123)

    def test_own_dirs(self):
        assert self.is_own() is True

    @for_every_dir
    def test_a_missing_dir(self, path):
        self.fs.shutil_rmtree(path)

        assert self.is_own() is True

    @for_every_dir
    def test_a_dir_of_another_user(self, path):
        self.fs.set_owner(path, 456)

        assert self.is_own() is False

    @for_every_dir
    def test_a_symlink_to_an_own_dir(self, path):
        self.fs.shutil_move(path, '/elsewhere')
        self.fs.symlink('/elsewhere', path)

        assert self.is_own() is False

    def test_a_dir_that_is_deleted_during_the_check(self):
        def get_owner(path):
            raise OSError(errno.ENOENT, 'No such file or directory', path)

        self.fs.get_owner = get_owner

        assert self.is_own() is False
