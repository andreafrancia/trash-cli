import pytest
from six import StringIO

from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from tests.support.put.real_and_fake_env import env, real_and_fake
from trashcli.empty.empty_cmd import EmptyCmd
from trashcli.lib.my_input import Input

env = env  # the fixture, imported from its module


class ReplyAfter(Input):
    def __init__(self, action):
        self.action = action

    def read_input(self, prompt):
        self.action()
        return 'y'


class TestEmptySkipsSymlinkedTrashDirs:
    @pytest.fixture(autouse=True)
    def setup_trash_dir(self, env, monkeypatch):
        self.fs, self.monkeypatch = env.fs, monkeypatch
        self.err = StringIO()
        self.volume = env.path('vol')
        self.trash_dir = env.path('vol/.Trash-123')
        self.kept = env.path('docs/files/kept')
        env.fs.makedirs(env.path('docs/files'))
        env.fs.write_file(self.kept, '')

    @pytest.mark.parametrize('link, target', [
        ('', 'docs'), ('/info', 'docs/files'), ('/files', 'docs/files')])
    @real_and_fake()
    def test_no_file_outside_is_deleted(self, env, link, target):
        env.fs.mkdirs(self.volume if link == '' else self.trash_dir)
        env.fs.symlink(env.path(target), self.trash_dir + link)

        self.run_empty(['-f'])

        assert env.fs.path_exists(self.kept)
        self.assert_the_skip_is_reported_once()

    @real_and_fake()
    def test_a_trash_dir_replaced_while_the_question_is_open(self, env):
        env.fs.makedirs(self.trash_dir + '/files')

        def replace_it():
            env.fs.rmdir(self.trash_dir + '/files')
            env.fs.symlink(env.path('docs/files'), self.trash_dir + '/files')

        self.run_empty(['-i'], ReplyAfter(replace_it))

        assert env.fs.path_exists(self.kept)
        self.assert_the_skip_is_reported_once()

    @real_and_fake()
    def test_a_real_trash_dir_is_emptied_after_the_question(self, env):
        self.trash_a_file()

        self.run_empty(['-i'], ReplyAfter(lambda: None))

        assert env.fs.listdir(self.trash_dir + '/files') == []

    @real_and_fake()
    def test_only_the_confirmed_trash_dirs_are_emptied(self, env):
        env.fs.mkdirs(self.volume)

        self.run_empty(['-i'], ReplyAfter(self.trash_a_file))

        assert env.fs.listdir(self.trash_dir + '/files') == ['trashed']

    def assert_the_skip_is_reported_once(self):
        assert self.err.getvalue() == (
            'trash-empty: TrashDir skipped because of a symlink: %s\n'
            % self.trash_dir)

    def trash_a_file(self):
        self.fs.makedirs(self.trash_dir + '/files')
        self.fs.write_file(self.trash_dir + '/files/trashed', '')

    def run_empty(self, args, user_input=None):
        self.monkeypatch.setattr('trashcli.empty.empty_action.RealInput',
                                 lambda: user_input)
        EmptyCmd(argv0='trash-empty', out=StringIO(), err=self.err,
                 volumes_listing=FakeVolumesListing([self.volume]), now=None,
                 fs=self.fs, version='unused', volumes=self.fs,
                 ).run_cmd(args, {}, uid=123)
