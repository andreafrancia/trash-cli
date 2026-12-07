from trashcli.fslib.real.real_entries_if_dir_exists import \
    RealEntriesIfDirExists

from tests.support.put.real_and_fake_env import env, real_and_fake

env = env  # the fixture, imported from its module


class TestEntriesIfDirExistsLikeRealFs:
    @real_and_fake()
    def test_entries_of_an_existing_dir(self, env):
        env.fs.mkdirs(env.path('dir'))
        env.fs.write_file(env.path('dir/a'), 'a')
        env.fs.write_file(env.path('dir/b'), 'b')

        assert (sorted(listdir_if_exists(
            env.fs, env.path('dir'))) == ['a', 'b'])

    @real_and_fake()
    def test_entries_of_a_missing_dir_are_empty(self, env):
        assert list(listdir_if_exists(env.fs, env.path('missing'))) == []

def listdir_if_exists(fs, path):
    return RealEntriesIfDirExists(fs).entries_if_dir_exists(path)