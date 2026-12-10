import pytest

from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Iterable
    from trashcli.fslib.protocols.fs import Fs
    from tests.support.put.real_and_fake_env import Env

from tests.support.fs.unreadable import Unreadable


class EnvFixtures:
    @staticmethod
    @pytest.fixture(name='unreadable')
    def unreadable_fixture(env):  # type: (Env) -> Iterable[Unreadable]
        u = Unreadable(env.fs, env.base)
        yield u
        u.make_readable()

    @staticmethod
    @pytest.fixture(name='fs')
    def fs_fixture(env):  # type: (Env) -> Fs
        return env.fs

env_fixtures = EnvFixtures()
