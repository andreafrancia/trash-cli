from tests.support.put.real_and_fake_env import env, real_and_fake
from trashcli.fslib import rm

env = env  # the fixture, imported from its module


class TestRemoveFileIfExistsLikeRealFs:
    @real_and_fake()
    def test_remove_file_if_exists_removes_a_file(self, env):
        env.fs.write_file(env.path('file'), 'contents')

        rm.remove_file_if_exists(env.fs, env.path('file'))

        assert env.fs.path_lexists(env.path('file')) is False

    @real_and_fake()
    def test_remove_file_if_exists_ignores_a_missing_file(self, env):
        rm.remove_file_if_exists(env.fs, env.path('missing'))

        assert env.fs.path_lexists(env.path('missing')) is False

    @real_and_fake()
    def test_remove_file_if_exists_removes_a_dangling_symlink(self, env):
        env.fs.symlink('missing-target', env.path('link'))

        rm.remove_file_if_exists(env.fs, env.path('link'))

        assert env.fs.path_lexists(env.path('link')) is False

    @real_and_fake()
    def test_remove_file_if_exists_removes_a_dir_with_its_content(self, env):
        env.fs.mkdirs(env.path('dir'))
        env.fs.write_file(env.path('dir/a'), 'a')

        rm.remove_file_if_exists(env.fs, env.path('dir'))

        assert env.fs.path_lexists(env.path('dir')) is False
