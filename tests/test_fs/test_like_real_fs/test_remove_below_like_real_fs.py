import pytest

from tests.support.fs.env_fixtures import env_fixtures
from tests.support.put.real_and_fake_env import env, real_and_fake

env = env  # the fixture, imported from its module
fs = env_fixtures.fs_fixture
unreadable = env_fixtures.unreadable_fixture


class TestRemoveBelowLikeRealFs:
    @real_and_fake()
    def test_it_removes_a_file(self, env, fs):
        fs.write_file(env.path('file'), '')

        fs.remove_below(env.base, env.path('file'))

        assert not fs.path_lexists(env.path('file'))

    @real_and_fake()
    def test_a_missing_file_is_an_error(self, env, fs):
        with pytest.raises((IOError, OSError)):
            fs.remove_below(env.base, env.path('missing'))

    @real_and_fake()
    def test_a_missing_base_is_an_error(self, env, fs):
        with pytest.raises((IOError, OSError)):
            fs.remove_below(env.path('missing'), env.path('missing/file'))

    @real_and_fake()
    def test_it_removes_dirs_that_are_read_only_at_every_level(
            self, env, fs, unreadable):
        env.skip_on_old_python()
        fs.makedirs(env.path('dir/sub/deep'))
        fs.write_file(env.path('dir/file'), '')
        fs.write_file(env.path('dir/sub/deep/file'), '')
        for read_only in ('dir/sub/deep', 'dir/sub', 'dir'):
            unreadable.chmod(env.path(read_only), 'r-x')

        fs.remove_below(env.base, env.path('dir'))

        assert not fs.path_lexists(env.path('dir'))

    @real_and_fake()
    def test_the_target_of_a_symlink_is_kept(self, env, fs):
        fs.makedirs(env.path('outside'))
        fs.write_file(env.path('outside/kept'), '')
        fs.mkdir(env.path('dir'))
        fs.symlink(env.path('outside'), env.path('dir/link'))
        fs.symlink(env.path('outside'), env.path('link'))

        fs.remove_below(env.base, env.path('dir'))
        fs.remove_below(env.base, env.path('link'))

        assert not fs.path_lexists(env.path('dir'))
        assert not fs.path_lexists(env.path('link'))
        assert fs.path_exists(env.path('outside/kept'))

    @pytest.mark.parametrize('link', ['trash', 'trash/files'])
    @real_and_fake()
    def test_a_symlink_below_base_is_not_followed(self, env, fs, link):
        env.skip_on_old_python()
        self.make_link_to_outside(env, fs, link)

        with pytest.raises(OSError):
            fs.remove_below(env.base, env.path('trash/files/x'))

        assert fs.path_exists(env.path('outside/files/x'))

    @pytest.mark.parametrize('link', ['trash', 'trash/files'])
    @real_and_fake()
    def test_a_symlink_above_base_is_followed(self, env, fs, link):
        self.make_link_to_outside(env, fs, link)

        fs.remove_below(env.path('trash/files'), env.path('trash/files/x'))

        assert not fs.path_exists(env.path('outside/files/x'))

    @real_and_fake()
    def test_the_permissions_are_restored_if_it_fails(
            self, env, fs, unreadable):
        fs.makedirs(env.path('dir/sub/unreadable'))
        unreadable.make_unreadable(env.path('dir/sub/unreadable'))
        unreadable.chmod(env.path('dir/sub'), 'r-x')
        unreadable.chmod(env.path('dir'), 'r-x')

        with pytest.raises(OSError):
            fs.remove_below(env.base, env.path('dir'))

        assert fs.get_mod(env.path('dir')) == 0o500
        assert fs.get_mod(env.path('dir/sub')) == 0o500

    def make_link_to_outside(self, env, fs, link):
        fs.makedirs(env.path('outside/files'))
        fs.write_file(env.path('outside/files/x'), '')
        if link == 'trash/files':
            fs.mkdir(env.path('trash'))
        fs.symlink(env.path(link.replace('trash', 'outside')), env.path(link))
