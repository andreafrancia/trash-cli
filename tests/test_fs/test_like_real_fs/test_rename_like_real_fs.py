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
    def test_a_dir_moved_to_another_dir_needs_write_permission(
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
    def test_a_read_only_file_can_be_moved_to_another_dir(self, env, fs):
        # type: (Env, Fs) -> None
        fs.mkdir(env.path('src'))
        fs.write_file(env.path('src/file'), 'content')
        fs.chmod(env.path('src/file'), 0o444)
        fs.mkdir(env.path('dest'))

        fs.rename(env.path('src/file'), env.path('dest/file'))

        assert fs.read_file(env.path('dest/file')) == 'content'
