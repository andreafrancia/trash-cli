import errno
import os

import pytest

from tests.support.errorcodes import error_code
from tests.support.fs.env_fixtures import env_fixtures
from tests.support.put.real_and_fake_env import env, real_and_fake
from trashcli.lib.remove_from_trash import remove_from_trash

env = env  # the fixture, imported from its module
unreadable = env_fixtures.unreadable_fixture

HAS_FWALK = hasattr(os, 'fwalk')
needs_fwalk = pytest.mark.skipif(not HAS_FWALK, reason='Python before 3.3')
only_fake = pytest.mark.parametrize('env', ['fake'], indirect=True)
only_real = pytest.mark.parametrize('env', ['real'], indirect=True)


class TestRemoveFromTrash:
    @pytest.fixture(autouse=True)
    def setup_trashed_dir(self, env):
        self.trashed = env.path('data/Trash/files/trashed')
        env.fs.mkdirs(self.trashed + '/dir/subdir/last')

    def make_read_only(self, unreadable):
        unreadable.chmod(self.trashed + '/dir/subdir', 'r-xr-xr-x')
        unreadable.chmod(self.trashed + '/dir', 'r--r--r--')

    def remove_trashed(self, env, xdg_data_home='data'):
        remove_from_trash(env.fs, self.trashed, {
            'HOME': '/home/user', 'XDG_DATA_HOME': env.path(xdg_data_home)})

    @needs_fwalk
    @real_and_fake()
    def test_dirs_without_write_permission_are_removed(self, env, unreadable):
        self.make_read_only(unreadable)

        self.remove_trashed(env)

        assert env.fs.path_lexists(self.trashed) is False

    @needs_fwalk
    @real_and_fake()
    def test_the_target_of_a_symlink_does_not_change(self, env, unreadable):
        env.fs.mkdirs(env.path('target/dir'))
        unreadable.chmod(env.path('target'), 'r-x')
        env.fs.symlink(env.path('target'), self.trashed + '/dir/subdir/link')
        self.make_read_only(unreadable)

        self.remove_trashed(env)

        assert env.fs.path_lexists(self.trashed) is False
        assert env.fs.get_mod(env.path('target')) == 0o500
        assert env.fs.listdir(env.path('target')) == ['dir']

    @only_fake
    def test_an_empty_dir_of_another_user_is_removed(self, env, unreadable):
        env.fs.set_owner(self.trashed + '/dir/subdir/last', 456)
        self.make_read_only(unreadable)

        self.remove_trashed(env)

        assert env.fs.path_lexists(self.trashed) is False

    @only_fake
    def test_outside_of_the_home_trash_it_fails(self, env, unreadable):
        self.make_read_only(unreadable)

        with pytest.raises(OSError) as excinfo:
            self.remove_trashed(env, xdg_data_home='other')

        assert error_code(excinfo) == 'EACCES'
        assert env.fs.path_lexists(self.trashed + '/dir/subdir/last') is True

    @only_fake
    def test_another_error_does_not_change_permissions(self, env):
        def shutil_rmtree(path):
            raise OSError(errno.EBUSY, 'Device or resource busy', path)

        env.fs.shutil_rmtree = shutil_rmtree
        env.fs.fwalk = None  # it must not be used

        with pytest.raises(OSError) as excinfo:
            self.remove_trashed(env)

        assert error_code(excinfo) == 'EBUSY'

    @pytest.mark.slow
    @only_real
    def test_it_fails_without_fwalk(self, env, unreadable, monkeypatch):
        monkeypatch.delattr(os, 'fwalk', raising=False)
        self.make_read_only(unreadable)

        with pytest.raises(OSError) as excinfo:
            self.remove_trashed(env)

        assert error_code(excinfo) == 'EACCES'
