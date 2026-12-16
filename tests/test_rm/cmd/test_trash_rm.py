import pytest

from tests.support.asserts import assert_starts_with
from tests.support.fs_fixture import fake_fs_fixture
from tests.support.user.rm_user import RmUser
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from trashcli.fslib.protocols.fs import Fs

fs = fake_fs_fixture

class TestTrashRmCmdRun:
    @pytest.fixture(autouse=True)
    def setup_user(self, fs):  # type: (Fs) -> None
        self.user = RmUser(fs)

    def test_without_arguments(self):  # type: () -> None
        self.user.run_rm([])

        assert_starts_with(self.user.stderr,
                           'Usage:\n    trash-rm PATTERN\n\nPlease specify PATTERN.\n')

    def test_without_pattern_argument(self):  # type: () -> None
        self.user.add_volume('/vol1')

        self.user.run_rm([''])

        assert '' == self.user.stderr
