import errno

import pytest

from tests.support.errorcodes import error_code
from tests.support.fs.env_fixtures import env_fixtures
from tests.support.fs.unreadable import Unreadable
from tests.support.put.real_and_fake_env import env, real_and_fake, Env
from trashcli.fslib.protocols.fs import Fs

env = env  # the fixture, imported from its module
fs = env_fixtures.fs_fixture
unreadable = env_fixtures.unreadable_fixture

# Characterization of RealFs.remove (os.remove): FakeFs has to behave the same
# way.
class TestRemoveLikeRealFs:
    @real_and_fake()
    def test_removes_a_file(self, env, fs):
        # type: (Env, Fs) -> None
        fs.write_file(env.path('file'), 'a')

        fs.remove(env.path('file'))

        assert fs.path_lexists(env.path('file')) is False

    @real_and_fake()
    def test_removes_a_symlink_not_its_target(self, env, fs):
        # type: (Env, Fs) -> None
        fs.write_file(env.path('target'), 'a')
        fs.symlink(env.path('target'), env.path('link'))

        fs.remove(env.path('link'))

        assert fs.path_lexists(env.path('link')) is False
        assert fs.path_lexists(env.path('target')) is True

    @real_and_fake()
    def test_removes_a_dangling_symlink(self, env, fs):
        # type: (Env, Fs) -> None
        fs.symlink('missing-target', env.path('link'))

        fs.remove(env.path('link'))

        assert fs.path_lexists(env.path('link')) is False

    @real_and_fake()
    def test_fails_on_a_missing_path(self, env, fs):
        # type: (Env, Fs) -> None
        with pytest.raises(OSError) as excinfo:
            fs.remove(env.path('missing'))

        assert excinfo.value.errno == errno.ENOENT

    @real_and_fake()
    def test_fails_on_a_dir_and_leaves_it(self, env, fs):
        # type: (Env, Fs) -> None
        fs.mkdir(env.path('dir'))

        with pytest.raises(OSError) as excinfo:
            fs.remove(env.path('dir'))

        assert error_code(excinfo) in ['EPERM', 'EISDIR']
        assert fs.path_isdir(env.path('dir')) is True

    @real_and_fake()
    def test_does_not_touch_the_other_entries(self, env, fs):
        # type: (Env, Fs) -> None
        fs.write_file(env.path('a'), 'a')
        fs.write_file(env.path('b'), 'b')

        fs.remove(env.path('a'))

        assert sorted(fs.listdir(env.base)) == ['b']

    # to unlink an entry the parent dir needs write and search permissions
    @real_and_fake()
    def test_fails_when_the_parent_is_not_writable(self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.mkdir(env.path('parent'))
        fs.write_file(env.path('parent/file'), 'a')
        unreadable.chmod(env.path('parent'), 'r-x')

        with pytest.raises(OSError) as excinfo:
            fs.remove(env.path('parent/file'))

        assert excinfo.value.errno == errno.EACCES
        assert fs.path_lexists(env.path('parent/file')) is True

    @real_and_fake()
    def test_fails_when_the_parent_is_not_searchable(self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.mkdir(env.path('parent'))
        fs.write_file(env.path('parent/file'), 'a')
        unreadable.chmod(env.path('parent'), 'rw-')

        with pytest.raises(OSError) as excinfo:
            fs.remove(env.path('parent/file'))

        assert excinfo.value.errno == errno.EACCES

    @real_and_fake()
    def test_the_permissions_of_the_file_itself_do_not_matter(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.write_file(env.path('file'), 'a')
        unreadable.chmod(env.path('file'), '---')

        fs.remove(env.path('file'))

        assert fs.path_lexists(env.path('file')) is False
