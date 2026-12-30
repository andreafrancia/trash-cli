import errno
import os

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
    def test_a_dir_that_cannot_be_renamed_is_left_as_it_was(
            self, env, fs, unreadable):
        # type: (Env, Fs, Unreadable) -> None
        fs.makedirs(env.path('src/dir/sub'))
        fs.write_file(env.path('src/dir/sub/file'), 'content')
        fs.mkdir(env.path('dest'))
        unreadable.chmod(env.path('src/dir'), 'r-x')

        with pytest.raises(OSError) as excinfo:
            clean_move(fs, env.path('src/dir'), env.path('dest/dir'))

        assert excinfo.value.errno == errno.EACCES
        assert fs.read_file(env.path('src/dir/sub/file')) == 'content'
        assert fs.listdir(env.path('dest')) == []

    @real_and_fake()
    def test_copies_across_file_systems(self, env, fs):
        # type: (Env, Fs) -> None
        fs.makedirs(env.path('src/dir/sub'))
        fs.write_file(env.path('src/dir/sub/file'), 'content')
        fs.mkdir(env.path('dest'))
        flexmock.flexmock(fs).should_receive('rename').and_raise(
            OSError(errno.EXDEV, os.strerror(errno.EXDEV)))

        clean_move(fs, env.path('src/dir'), env.path('dest/dir'))

        assert fs.read_file(env.path('dest/dir/sub/file')) == 'content'
        assert fs.listdir(env.path('src')) == []

    @real_and_fake()
    def test_copies_files_and_links_that_cannot_be_renamed(self, env, fs):
        # type: (Env, Fs) -> None
        fs.makedirs(env.path('src/dir'))
        fs.write_file(env.path('src/dir/file'), 'content')
        fs.symlink(env.path('src/dir'), env.path('src/link'))
        fs.mkdir(env.path('dest'))
        flexmock.flexmock(fs).should_receive('rename').and_raise(
            OSError(errno.EPERM, os.strerror(errno.EPERM)))

        clean_move(fs, env.path('src/link'), env.path('dest/link'))
        clean_move(fs, env.path('src/dir/file'), env.path('dest/file'))

        assert fs.readlink(env.path('dest/link')) == env.path('src/dir')
        assert fs.read_file(env.path('dest/file')) == 'content'
