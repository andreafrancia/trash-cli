import errno

import pytest

from tests.support.fs.env_fixtures import env_fixtures
from tests.support.fs.unreadable import Unreadable
from tests.support.put.real_and_fake_env import env, real_and_fake, Env
from trashcli.fslib.protocols.fs import Fs

env = env  # the fixture, imported from its module
fs = env_fixtures.fs_fixture
unreadable = env_fixtures.unreadable_fixture


# Characterization of RealFs.shutil_copytree (shutil.copytree with
# symlinks=True): FakeFs has to behave the same way.
class TestShutilCopytreeLikeRealFs:
    @real_and_fake()
    def test_copies_a_dir_with_its_content(self, env, fs):
        # type: (Env, Fs) -> None
        fs.makedirs(env.path('src/sub'))
        fs.write_file(env.path('src/sub/file'), 'content')

        fs.shutil_copytree(env.path('src'), env.path('dest'))

        assert fs.read_file(env.path('dest/sub/file')) == 'content'
        assert fs.read_file(env.path('src/sub/file')) == 'content'

    @real_and_fake()
    def test_copies_a_symlink_as_a_symlink(self, env, fs):
        # type: (Env, Fs) -> None
        fs.mkdir(env.path('src'))
        fs.symlink('missing-target', env.path('src/link'))

        fs.shutil_copytree(env.path('src'), env.path('dest'))

        assert fs.readlink(env.path('dest/link')) == 'missing-target'

    @real_and_fake()
    def test_keeps_the_modes(self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.makedirs(env.path('src/dir'))
        fs.write_file(env.path('src/dir/file'), 'a')
        fs.chmod(env.path('src/dir/file'), 0o640)
        unreadable.chmod(env.path('src/dir'), 'r-x')

        fs.shutil_copytree(env.path('src'), env.path('dest'))

        modes = (fs.get_mod(env.path('dest/dir')),
                 fs.get_mod(env.path('dest/dir/file')))
        unreadable.chmod(env.path('dest/dir'), 'rwx')
        assert modes == (0o500, 0o640)

    @real_and_fake()
    def test_fails_on_an_existing_dst_and_leaves_it(self, env, fs):
        # type: (Env, Fs) -> None
        fs.mkdir(env.path('src'))
        fs.write_file(env.path('src/file'), 'a')
        fs.mkdir(env.path('dest'))

        with pytest.raises(OSError) as excinfo:
            fs.shutil_copytree(env.path('src'), env.path('dest'))

        assert excinfo.value.errno == errno.EEXIST
        assert fs.listdir(env.path('dest')) == []
