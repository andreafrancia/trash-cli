import pytest
from six import StringIO

from tests.support.fakes.fake_trash_dir import FakeTrashDir
from tests.support.dirs.temp_dir import temp_dir_fixture
from tests.support.fs_fixture import real_fs_fixture
from tests.support.user.rm_user import RmUser
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from trashcli.fslib.protocols.fs import Fs
    from tests.support.dirs.my_path import MyPath

fs = real_fs_fixture
temp_dir = temp_dir_fixture

@pytest.mark.slow
class TestTrashRm:
    @pytest.fixture(autouse=True)
    def setup_fs(self, fs, temp_dir):  # type: (Fs, MyPath) -> None
        self.xdg_data_home = temp_dir
        self.stderr = StringIO()
        self.user = RmUser(fs)
        self.user.add_env('XDG_DATA_HOME', self.xdg_data_home)
        self.fake_trash_dir = FakeTrashDir(self.xdg_data_home / 'Trash', fs)

    def test_issue69(self):  # type: () -> None
        self.fake_trash_dir.add_trashinfo_without_path('foo')

        self.user.run_rm(['ignored'])

        assert (self.user.stderr ==
                "trash-rm: %s/Trash/info/foo.trashinfo: unable to parse 'Path'"
                '\n' % self.xdg_data_home)

    def test_integration(self):  # type: () -> None
        self.fake_trash_dir.add_trashinfo_basename_path("del", 'to/be/deleted')
        self.fake_trash_dir.add_trashinfo_basename_path("keep", 'to/be/kept')

        self.user.run_rm(['delete*'])

        assert self.fake_trash_dir.ls_info() == ['keep.trashinfo']
