import errno

import pytest

from tests.support.fs.env_fixtures import env_fixtures
from tests.support.fs.unreadable import Unreadable
from tests.support.put.real_and_fake_env import env, real_and_fake, Env
from trashcli.fslib.protocols.fs import Fs

env = env  # the fixture, imported from its module
fs = env_fixtures.fs_fixture
unreadable = env_fixtures.unreadable_fixture


# Characterization of RealFs.rename (os.rename): FakeFs has to behave the same
# way.
class TestRenameLikeRealFs:
    @real_and_fake()
    def test_renames_a_file(self, env, fs):
        # type: (Env, Fs) -> None
        fs.write_file(env.path('a'), 'content')

        fs.rename(env.path('a'), env.path('b'))

        assert fs.listdir(env.base) == ['b']
        assert fs.read_file(env.path('b')) == 'content'

    @real_and_fake()
    def test_moves_a_dir_with_its_content_to_another_parent(self, env, fs):
        # type: (Env, Fs) -> None
        fs.makedirs(env.path('src/dir'))
        fs.write_file(env.path('src/dir/file'), 'content')
        fs.mkdir(env.path('dest'))

        fs.rename(env.path('src/dir'), env.path('dest/dir'))

        assert fs.listdir(env.path('src')) == []
        assert fs.read_file(env.path('dest/dir/file')) == 'content'

    @real_and_fake()
    def test_fails_on_a_missing_path(self, env, fs):
        # type: (Env, Fs) -> None
        with pytest.raises(OSError) as excinfo:
            fs.rename(env.path('missing'), env.path('b'))

        assert excinfo.value.errno == errno.ENOENT

    @real_and_fake()
    def test_fails_when_the_parent_of_src_is_not_writable(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.mkdir(env.path('src'))
        fs.write_file(env.path('src/file'), 'a')
        unreadable.chmod(env.path('src'), 'r-x')

        with pytest.raises(OSError) as excinfo:
            fs.rename(env.path('src/file'), env.path('file'))

        assert excinfo.value.errno == errno.EACCES
        assert fs.path_lexists(env.path('src/file')) is True

    @real_and_fake()
    def test_fails_when_the_parent_of_dst_is_not_writable(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.write_file(env.path('file'), 'a')
        fs.mkdir(env.path('dest'))
        unreadable.chmod(env.path('dest'), 'r-x')

        with pytest.raises(OSError) as excinfo:
            fs.rename(env.path('file'), env.path('dest/file'))

        assert excinfo.value.errno == errno.EACCES
        assert fs.path_lexists(env.path('file')) is True

    @real_and_fake()
    def test_a_dir_that_changes_parent_needs_write_permission(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.makedirs(env.path('src/dir'))
        fs.mkdir(env.path('dest'))
        unreadable.chmod(env.path('src/dir'), 'r-x')

        with pytest.raises(OSError) as excinfo:
            fs.rename(env.path('src/dir'), env.path('dest/dir'))

        assert excinfo.value.errno == errno.EACCES
        assert fs.path_isdir(env.path('src/dir')) is True

    @real_and_fake()
    def test_a_dir_that_keeps_its_parent_needs_no_write_permission(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.mkdir(env.path('dir'))
        unreadable.chmod(env.path('dir'), 'r-x')

        fs.rename(env.path('dir'), env.path('renamed'))

        unreadable.chmod(env.path('renamed'), 'rwx')
        assert fs.listdir(env.base) == ['renamed']
