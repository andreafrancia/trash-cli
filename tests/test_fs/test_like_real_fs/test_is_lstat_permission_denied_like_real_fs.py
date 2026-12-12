from tests.support.put.real_and_fake_env import env, real_and_fake

env = env  # the fixture, imported from its module


class TestIsLstatPermissionDeniedLikeRealFs:
    @real_and_fake()
    def test_false_for_normal_and_missing_paths(self, env):
        env.fs.write_file(env.path('file'), 'a')

        assert env.fs.is_lstat_permission_denied(env.path('file')) is False
        assert env.fs.is_lstat_permission_denied(env.path('missing')) is False

    @real_and_fake()
    def test_false_for_unsearchable_dir_itself(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.is_lstat_permission_denied(
                env.path('locked')) is False
            assert env.fs.path_isdir(env.path('locked')) is True
        finally:
            env.fs.chmod(env.path('locked'), 0o755)

    @real_and_fake()
    def test_true_for_paths_inside_000_dir(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.write_file(env.path('locked/file'), 'a')
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.is_lstat_permission_denied(
                env.path('locked/file')) is True
            assert env.fs.is_lstat_permission_denied(
                env.path('locked/sub/file')) is True
            assert env.fs.path_lexists(env.path('locked/file')) is False
            assert env.fs.path_exists(env.path('locked/file')) is False
            assert env.fs.is_symlink(env.path('locked/file')) is False
            assert env.fs.path_isdir(env.path('locked/file')) is False
            assert env.fs.path_isfile(env.path('locked/file')) is False
        finally:
            env.fs.chmod(env.path('locked'), 0o755)

    @real_and_fake()
    def test_true_for_file_inside_600_dir(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.write_file(env.path('locked/file'), 'a')
        env.fs.chmod(env.path('locked'), 0o600)

        try:
            assert env.fs.is_lstat_permission_denied(
                env.path('locked/file')) is True
        finally:
            env.fs.chmod(env.path('locked'), 0o755)

    @real_and_fake()
    def test_false_for_symlink_in_searchable_dir_pointing_into_000_dir(self,
                                                                       env):
        env.fs.mkdir(env.path('locked'))
        env.fs.write_file(env.path('locked/file'), 'a')
        env.fs.symlink(env.path('locked/file'), env.path('link'))
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.is_lstat_permission_denied(env.path('link')) is False
            assert env.fs.is_symlink(env.path('link')) is True
            assert env.fs.path_lexists(env.path('link')) is True
            assert env.fs.path_exists(env.path('link')) is False
        finally:
            env.fs.chmod(env.path('locked'), 0o755)

    @real_and_fake()
    def test_true_when_intermediate_symlink_points_to_000_dir(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.write_file(env.path('locked/file'), 'a')
        env.fs.symlink(env.path('locked'), env.path('link_to_locked'))
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.is_lstat_permission_denied(
                env.path('link_to_locked/file')) is True
        finally:
            env.fs.chmod(env.path('locked'), 0o755)

    @real_and_fake()
    def test_true_for_trailing_slash_symlink_pointing_into_000_dir(self, env):
        env.fs.mkdir(env.path('locked'))
        env.fs.mkdir(env.path('locked/sub'))
        env.fs.write_file(env.path('locked/file'), 'a')
        env.fs.symlink(env.path('locked/file'), env.path('link_to_file'))
        env.fs.symlink(env.path('locked/sub'), env.path('link_to_sub'))
        env.fs.symlink(env.path('link_to_sub'), env.path('link_chain'))
        env.fs.chmod(env.path('locked'), 0o000)

        try:
            assert env.fs.is_lstat_permission_denied(
                env.path('link_to_file') + '/') is True
            assert env.fs.is_lstat_permission_denied(
                env.path('link_to_sub') + '/') is True
            assert env.fs.is_lstat_permission_denied(
                env.path('link_chain') + '/') is True
        finally:
            env.fs.chmod(env.path('locked'), 0o755)
