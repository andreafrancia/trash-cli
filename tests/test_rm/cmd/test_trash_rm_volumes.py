import pytest

from tests.support.fakes.fake_trash_dir import FakeTrashDir
from tests.support.dirs.temp_dir import temp_dir_fixture
from tests.support.fs_fixture import fake_fs_fixture
from tests.support.user.rm_user import RmUser
from trashcli.compat import TYPE_CHECKING
from trashcli.trash_dirs_scanner import skipped_because_not_own

if TYPE_CHECKING:
    from trashcli.fslib.protocols.fs import Fs
    from tests.support.dirs.my_path import MyPath
    from tests.support.put.fake_fs.fake_fs import FakeFs

fs = fake_fs_fixture
temp_dir = temp_dir_fixture


@pytest.mark.slow
class TestTrashRmVolumes:
    @pytest.fixture(autouse=True)
    def user(self, fs):  # type: (Fs) -> RmUser
        return RmUser(fs)

    @pytest.fixture(autouse=True)
    def vol1_trash(self, fs, temp_dir):
        # type: (Fs, MyPath) -> FakeTrashDir
        vol1_trash = FakeTrashDir(temp_dir / 'vol1' / '.Trash-123', fs)
        vol1_trash.add_trashinfo_basename_path("del", 'to/be/deleted')
        vol1_trash.add_trashinfo_basename_path("keep", 'to/be/kept')
        assert vol1_trash.ls_info() == ['del.trashinfo', 'keep.trashinfo']
        return vol1_trash

    def test_rm__when_vol1_is_real_volume(self,
                                          user,  # type: RmUser
                                          vol1_trash,  # type: FakeTrashDir
                                          temp_dir,  # type: MyPath
                                          ):  # type: (...) -> None
        user.add_volume(temp_dir / 'vol1')

        user.run_rm(['delete*'])

        assert vol1_trash.ls_info() == ['keep.trashinfo']

    def test_rm__when_the_trash_dir_belongs_to_another_user(
            self, fs, user, vol1_trash, temp_dir):
        # type: (FakeFs, RmUser, FakeTrashDir, MyPath) -> None
        user.add_volume(temp_dir / 'vol1')
        fs.set_owner(vol1_trash.path, 456)

        user.run_rm(['delete*'])

        assert vol1_trash.ls_info() == ['del.trashinfo', 'keep.trashinfo']
        assert user.stderr == (
            'trash-rm: %s\n' % skipped_because_not_own(vol1_trash.path))

    def test_rm__when_vol1_is_just_a_dir(self, user, vol1_trash):
        # type: (RmUser, FakeTrashDir) -> None

        user.run_rm(['delete*'])

        # does not remove anything because /vol1/.Trash-123 is not a real trash
        # dir as /vol1 is not a real volume.
        assert vol1_trash.ls_info() == ['del.trashinfo', 'keep.trashinfo']
