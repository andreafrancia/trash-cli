from tests.support.put.real_and_fake_env import env, real_and_fake

env = env  # the fixture, imported from its module


class TestUnsearchableDirLikeRealFs:
    @real_and_fake()
    def test_unsearchable_dir_itself_is_still_a_dir(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.path_isdir(env.path('locked')) is True
        finally:
            env.fs.chmod(env.path('locked'), 0o755)

    @real_and_fake()
    def test_entries_inside_000_dir_look_missing(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.write_file(env.path('locked/file'), 'a')
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.path_lexists(env.path('locked/file')) is False
            assert env.fs.path_exists(env.path('locked/file')) is False
            assert env.fs.is_symlink(env.path('locked/file')) is False
            assert env.fs.path_isdir(env.path('locked/file')) is False
            assert env.fs.path_isfile(env.path('locked/file')) is False
        finally:
            env.fs.chmod(env.path('locked'), 0o755)

    @real_and_fake()
    def test_symlink_in_searchable_dir_pointing_into_000_dir(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.write_file(env.path('locked/file'), 'a')
        env.fs.symlink(env.path('locked/file'), env.path('link'))
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.is_symlink(env.path('link')) is True
            assert env.fs.path_lexists(env.path('link')) is True
            assert env.fs.path_exists(env.path('link')) is False
        finally:
            env.fs.chmod(env.path('locked'), 0o755)
