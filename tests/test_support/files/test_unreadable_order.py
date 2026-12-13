import pytest

from tests.support.dirs.my_path import MyPath
from tests.support.dirs.temp_dir import temp_dir_fixture
from tests.support.errorcodes import error_code
from tests.support.fs.unreadable import unreadable_fixture, Unreadable
from tests.support.fs_fixture import real_fs_fixture
from trashcli.fslib.protocols.fs import Fs

fs = real_fs_fixture
temp_dir = temp_dir_fixture
unreadable = unreadable_fixture


@pytest.mark.slow
class TestUnreadableOrder:
    @pytest.fixture(autouse=True)
    def setup_dirs(self, fs, temp_dir):  # type: (Fs, MyPath) -> None
        self.parent = temp_dir / 'parent'
        self.sub = temp_dir / 'parent' / 'sub'
        fs.makedirs(self.sub)

    def test_children_changed_before_the_parent_are_restored(
            self, fs, unreadable):  # type: (Fs, Unreadable) -> None
        unreadable.make_unreadable(self.sub)
        unreadable.make_unreadable(self.parent)

        unreadable.make_readable()

        assert fs.listdir(self.sub) == []

    def test_the_parent_can_not_be_changed_before_its_children(
            self, unreadable):  # type: (Unreadable) -> None
        # Not supported: it is only a simple implementation to help the tests
        unreadable.make_unreadable(self.parent)

        with pytest.raises(OSError) as e:
            unreadable.make_unreadable(self.sub)

        assert error_code(e) == 'EACCES'
