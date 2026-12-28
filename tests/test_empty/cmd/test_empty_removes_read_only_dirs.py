import pytest
from six import StringIO

from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from tests.support.fs.env_fixtures import env_fixtures
from tests.support.put.real_and_fake_env import env, real_and_fake
from trashcli.empty.empty_cmd import EmptyCmd

env = env  # the fixture, imported from its module
fs = env_fixtures.fs_fixture
unreadable = env_fixtures.unreadable_fixture


class TestEmptyRemovesReadOnlyDirs:
    @pytest.mark.parametrize('trash_dir', ['home/Trash', 'vol/.Trash-123'])
    @real_and_fake()
    def test_a_trashed_dir_with_read_only_dirs(
            self, env, fs, unreadable, trash_dir):
        env.skip_on_old_python()
        trashed = env.path(trash_dir + '/files/go')
        fs.makedirs(trashed + '/pkg/mod')
        fs.write_file(trashed + '/pkg/mod/file', '')
        unreadable.chmod(trashed + '/pkg/mod', 'r-x')
        unreadable.chmod(trashed + '/pkg', 'r-x')

        assert self.run_empty(env) == ''

        assert fs.listdir(env.path(trash_dir + '/files')) == []

    @pytest.mark.parametrize('link, target', [
        ('home/Trash', 'elsewhere'),
        ('home/Trash/files', 'elsewhere/files')])
    @real_and_fake()
    def test_the_home_trash_can_have_symlinks(self, env, fs, link, target):
        fs.makedirs(env.path('elsewhere/files'))
        fs.write_file(env.path('elsewhere/files/trashed'), '')
        fs.mkdirs(env.path(link.rpartition('/')[0]))
        fs.symlink(env.path(target), env.path(link))

        assert self.run_empty(env) == ''

        assert fs.listdir(env.path('elsewhere/files')) == []

    @pytest.mark.parametrize('replaced', ['.Trash-123', '.Trash-123/files'])
    @real_and_fake()
    def test_a_trash_dir_replaced_while_it_is_emptied(
            self, env, fs, monkeypatch, replaced):
        env.skip_on_old_python()
        fs.makedirs(env.path('vol/.Trash-123/files/x'))
        fs.makedirs(env.path('docs/files/x'))
        fs.write_file(env.path('docs/files/x/kept'), '')
        path_lexists = fs.path_lexists

        def replace_it(path):
            if not path_lexists(env.path('gone')):
                fs.shutil_move(env.path('vol/' + replaced), env.path('gone'))
                fs.symlink(env.path(replaced.replace('.Trash-123', 'docs')),
                           env.path('vol/' + replaced))
            return path_lexists(path)

        monkeypatch.setattr(fs, 'path_lexists', replace_it)

        assert 'cannot remove' in self.run_empty(env)

        assert fs.path_exists(env.path('docs/files/x/kept'))

    @real_and_fake()
    def test_a_trash_dir_with_trashinfo_replaced_while_it_is_emptied(
            self, env, fs, monkeypatch):
        env.skip_on_old_python()
        for trash_dir in ('vol/.Trash-123', 'docs'):
            fs.makedirs(env.path(trash_dir + '/files'))
            fs.makedirs(env.path(trash_dir + '/info'))
            fs.write_file(env.path(trash_dir + '/files/x'), '')
            fs.write_file(env.path(trash_dir + '/info/x.trashinfo'), '')
        path_lexists = fs.path_lexists

        def replace_it(path):
            if not path_lexists(env.path('gone')):
                fs.shutil_move(env.path('vol/.Trash-123'), env.path('gone'))
                fs.symlink(env.path('docs'), env.path('vol/.Trash-123'))
            return path_lexists(path)

        monkeypatch.setattr(fs, 'path_lexists', replace_it)

        self.run_empty(env)

        assert fs.path_exists(env.path('docs/files/x'))
        assert fs.path_exists(env.path('docs/info/x.trashinfo'))

    def run_empty(self, env):
        err = StringIO()
        EmptyCmd(argv0='trash-empty', out=StringIO(), err=err,
                 volumes_listing=FakeVolumesListing([env.path('vol')]),
                 now=None, fs=env.fs, version='unused', volumes=env.fs,
                 ).run_cmd(['-f'], {'XDG_DATA_HOME': env.path('home')}, 123)
        return err.getvalue()
