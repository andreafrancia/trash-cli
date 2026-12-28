import pytest
from six import StringIO

from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from tests.support.fs.env_fixtures import env_fixtures
from tests.support.put.real_and_fake_env import env, real_and_fake
from trashcli.rm.main import RmFileSystemReaderImpl
from trashcli.rm.rm_cmd import RmCmd

env = env  # the fixture, imported from its module
fs = env_fixtures.fs_fixture
unreadable = env_fixtures.unreadable_fixture


class TestRmRemovesReadOnlyDirs:
    @pytest.mark.parametrize('trash_dir', ['home/Trash', 'vol/.Trash-123'])
    @real_and_fake()
    def test_a_trashed_dir_with_a_read_only_dir(
            self, env, fs, unreadable, trash_dir):
        env.skip_on_old_python()
        self.trash_a_dir(env, fs, trash_dir)
        unreadable.chmod(env.path(trash_dir + '/files/go/mod'), 'r-x')

        self.run_rm(env)

        assert fs.listdir(env.path(trash_dir + '/files')) == []
        assert fs.listdir(env.path(trash_dir + '/info')) == []

    @pytest.mark.parametrize('replaced', ['files', 'info'])
    @real_and_fake()
    def test_a_trash_dir_replaced_while_it_is_read(
            self, env, fs, monkeypatch, replaced):
        env.skip_on_old_python()
        self.trash_a_dir(env, fs, 'vol/.Trash-123')
        self.trash_a_dir(env, fs, 'docs')
        path_lexists = fs.path_lexists

        def replace_it(path):
            link = env.path('vol/.Trash-123/' + replaced)
            fs.shutil_move(link, env.path('gone'))
            fs.symlink(env.path('docs/' + replaced), link)
            return path_lexists(path)

        monkeypatch.setattr(fs, 'path_lexists', replace_it)

        with pytest.raises(OSError):
            self.run_rm(env)

        assert fs.path_exists(env.path('docs/files/go/mod/file'))
        assert fs.path_exists(env.path('docs/info/go.trashinfo'))

    def trash_a_dir(self, env, fs, trash_dir):
        fs.makedirs(env.path(trash_dir + '/info'))
        fs.makedirs(env.path(trash_dir + '/files/go/mod'))
        fs.write_file(env.path(trash_dir + '/files/go/mod/file'), '')
        fs.write_file(env.path(trash_dir + '/info/go.trashinfo'),
                      '[Trash Info]\nPath=go\n')

    def run_rm(self, env):
        RmCmd(environ={'XDG_DATA_HOME': env.path('home')},
              getuid=lambda: 123,
              volumes_listing=FakeVolumesListing([env.path('vol')]),
              stderr=StringIO(),
              file_reader=RmFileSystemReaderImpl(env.fs),
              ).run(['trash-rm', 'go'], 123)
