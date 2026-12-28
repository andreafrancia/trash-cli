import os

from tests.support.put.real_and_fake_env import env, real_and_fake

env = env  # the fixture, imported from its module


class TestOwnerOfLikeRealFs:
    @real_and_fake()
    def test_a_new_file_belongs_to_the_user(self, env):
        env.fs.write_file(env.path('file'), '')

        assert env.fs.owner_of(env.path('file')) == (
            os.getuid() if env.is_real else 123)

    @real_and_fake()
    def test_a_symlink_is_not_followed(self, env):
        env.fs.symlink('missing-target', env.path('link'))

        assert env.fs.owner_of(env.path('link')) == (
            os.getuid() if env.is_real else 123)
