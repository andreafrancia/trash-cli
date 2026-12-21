import errno
import os
from typing import cast

import flexmock
import pytest

from tests.support.fs.env_fixtures import env_fixtures
from tests.support.fs.unreadable import Unreadable
from tests.support.put.real_and_fake_env import env, real_and_fake, Env
from trashcli.fslib.clean_move import clean_move
from trashcli.fslib.protocols.fs import Fs

env = env  # the fixture, imported from its module
fs = env_fixtures.fs_fixture
unreadable = env_fixtures.unreadable_fixture


class TestCleanMove:
    @real_and_fake()
    def test_moves_a_file(self, env, fs):
        # type: (Env, Fs) -> None
        make_dirs(env, fs)
        fs.write_file(env.path('src/file'), 'content')

        clean_move(fs, env.path('src/file'), env.path('dest/file'))

        assert fs.read_file(env.path('dest/file')) == 'content'
        assert fs.listdir(env.path('src')) == []

    @real_and_fake()
    def test_moves_a_dir_with_its_content(self, env, fs):
        # type: (Env, Fs) -> None
        make_dirs(env, fs)
        fs.makedirs(env.path('src/dir/sub'))
        fs.write_file(env.path('src/dir/sub/file'), 'content')

        clean_move(fs, env.path('src/dir'), env.path('dest/dir'))

        assert fs.read_file(env.path('dest/dir/sub/file')) == 'content'
        assert fs.listdir(env.path('src')) == []

    @real_and_fake()
    def test_a_dir_with_content_that_cannot_be_renamed_is_left_complete(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        make_dirs(env, fs)
        fs.makedirs(env.path('src/dir/sub'))
        fs.write_file(env.path('src/dir/sub/file'), 'content')
        unreadable.chmod(env.path('src/dir'), 'r-x')
        flexmock.flexmock(fs).should_receive('shutil_copytree').never()

        with pytest.raises(OSError) as excinfo:
            clean_move(fs, env.path('src/dir'), env.path('dest/dir'))

        assert excinfo.value.errno == errno.EACCES
        assert fs.read_file(env.path('src/dir/sub/file')) == 'content'
        assert fs.listdir(env.path('dest')) == []

    @real_and_fake()
    def test_moves_an_empty_dir_that_cannot_be_renamed(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        make_dirs(env, fs)
        fs.mkdir(env.path('src/dir'))
        unreadable.chmod(env.path('src/dir'), 'r-x')

        clean_move(fs, env.path('src/dir'), env.path('dest/dir'))

        assert fs.listdir(env.path('dest')) == ['dir']
        assert fs.listdir(env.path('src')) == []


class TestCleanMoveAcrossFileSystems:
    @real_and_fake()
    def test_moves_a_file(self, env, fs):
        # type: (Env, Fs) -> None
        make_dirs(env, fs)
        fs.write_file(env.path('src/file'), 'content')

        clean_move(other_fs(env, fs), env.path('src/file'),
                   env.path('dest/file'))

        assert fs.read_file(env.path('dest/file')) == 'content'
        assert fs.listdir(env.path('src')) == []

    @real_and_fake()
    def test_moves_an_empty_dir_that_cannot_be_removed_step_by_step(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        make_dirs(env, fs)
        fs.mkdir(env.path('src/dir'))
        unreadable.chmod(env.path('src/dir'), 'r-x')

        clean_move(other_fs(env, fs), env.path('src/dir'),
                   env.path('dest/dir'))

        assert fs.listdir(env.path('dest')) == ['dir']
        assert fs.listdir(env.path('src')) == []

    @real_and_fake()
    def test_moves_a_dir_with_its_content(self, env, fs):
        # type: (Env, Fs) -> None
        make_dirs(env, fs)
        fs.makedirs(env.path('src/dir/sub'))
        fs.write_file(env.path('src/dir/sub/file'), 'content')
        fs.symlink('sub/file', env.path('src/dir/link'))

        clean_move(other_fs(env, fs), env.path('src/dir'),
                   env.path('dest/dir'))

        assert fs.read_file(env.path('dest/dir/sub/file')) == 'content'
        assert fs.readlink(env.path('dest/dir/link')) == 'sub/file'
        assert fs.listdir(env.path('src')) == []

    @real_and_fake()
    def test_moves_a_symlink_to_a_dir_not_the_dir(self, env, fs):
        # type: (Env, Fs) -> None
        make_dirs(env, fs)
        fs.mkdir(env.path('target'))
        fs.write_file(env.path('target/file'), 'content')
        fs.symlink(env.path('target'), env.path('src/link'))

        clean_move(other_fs(env, fs), env.path('src/link'),
                   env.path('dest/link'))

        assert fs.readlink(env.path('dest/link')) == env.path('target')
        assert fs.read_file(env.path('target/file')) == 'content'

    @real_and_fake()
    def test_an_existing_dest_is_left_as_it_is(self, env, fs):
        # type: (Env, Fs) -> None
        make_dirs(env, fs)
        fs.mkdir(env.path('src/dir'))
        fs.write_file(env.path('src/dir/file'), 'content')
        fs.mkdir(env.path('dest/dir'))
        fs.write_file(env.path('dest/dir/other'), 'other')

        with pytest.raises(OSError) as excinfo:
            clean_move(other_fs(env, fs), env.path('src/dir'),
                       env.path('dest/dir'))

        assert excinfo.value.errno == errno.EEXIST
        assert fs.listdir(env.path('dest/dir')) == ['other']
        assert fs.read_file(env.path('src/dir/file')) == 'content'

    @real_and_fake()
    def test_fails_with_the_error_of_the_copy(self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        make_dirs(env, fs)
        fs.mkdir(env.path('src/dir'))
        fs.write_file(env.path('src/dir/file'), 'content')
        unreadable.chmod(env.path('dest'), 'r-x')

        with pytest.raises(OSError) as excinfo:
            clean_move(other_fs(env, fs), env.path('src/dir'),
                       env.path('dest/dir'))

        assert 'Permission denied' in str(excinfo.value)
        assert fs.read_file(env.path('src/dir/file')) == 'content'

    @real_and_fake()
    def test_a_dir_that_cannot_be_removed_is_put_back(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        make_dirs(env, fs)
        fs.makedirs(env.path('src/dir/sub/subsub'))
        fs.write_file(env.path('src/dir/sub/subsub/file'), 'content')
        unreadable.chmod(env.path('src/dir'), 'r-x')

        with pytest.raises(OSError) as excinfo:
            clean_move(other_fs(env, fs), env.path('src/dir'),
                       env.path('dest/dir'))

        assert excinfo.value.errno == errno.EACCES
        assert fs.read_file(env.path('src/dir/sub/subsub/file')) == 'content'
        assert fs.listdir(env.path('src')) == ['dir']
        assert fs.listdir(env.path('dest')) == []


def make_dirs(env, fs):  # type: (Env, Fs) -> None
    fs.mkdir(env.path('src'))
    fs.mkdir(env.path('dest'))


def other_fs(env, fs):  # type: (Env, Fs) -> Fs
    return cast(Fs, OtherFileSystem(fs, env.path('dest')))


class OtherFileSystem(object):
    """Delegates to fs, but a rename into dest fails like a rename to another
    file system."""

    def __init__(self, fs, dest):  # type: (Fs, str) -> None
        self.fs = fs
        self.dest = dest

    def rename(self, src, dst):  # type: (str, str) -> None
        if dst.startswith(self.dest + '/'):
            raise OSError(errno.EXDEV, os.strerror(errno.EXDEV), src)
        self.fs.rename(src, dst)

    def __getattr__(self, name):
        return getattr(self.fs, name)
