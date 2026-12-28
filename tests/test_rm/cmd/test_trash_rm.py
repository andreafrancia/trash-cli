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

    def test_a_symlinked_trash_dir_is_reported(self, fs):  # type: (Fs) -> None
        fs.mkdirs('/docs/files')
        fs.mkdirs('/vol1')
        fs.symlink('/docs', '/vol1/.Trash-%s' % self.user.uid)
        self.user.add_volume('/vol1')

        self.user.run_rm(['*'])

        assert self.user.stderr == (
            'trash-rm: TrashDir skipped because of a symlink: '
            '/vol1/.Trash-%s\n' % self.user.uid)
