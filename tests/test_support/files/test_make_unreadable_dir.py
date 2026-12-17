import errno

import pytest

from tests.support.dirs.my_path import MyPath
from tests.support.dirs.temp_dir import temp_dir_fixture
from tests.support.fs.unreadable import unreadable_fixture, Unreadable
from tests.support.fs_fixture import real_fs_fixture, fsx_fixture, FsFixture
from trashcli.fslib import rm
from trashcli.fslib.protocols.fs import Fs

fs = real_fs_fixture
fsx = fsx_fixture
temp_dir = temp_dir_fixture
unreadable = unreadable_fixture


@pytest.mark.slow
class TestMakeUnreadableDir:
    @pytest.fixture(autouse=True)
    def setup_fs(self, fs, fsx, temp_dir, unreadable):
        # type: (Fs, FsFixture, MyPath, Unreadable) -> None
        self.fsx = fsx
        self.unreadable_dir = temp_dir / 'unreadable-dir'

        fs.makedirs(self.unreadable_dir)
        unreadable.make_unreadable(self.unreadable_dir)

    def test_the_directory_has_been_created(
            self, fs):  # type: (Fs) -> None
        assert fs.path_exists(self.unreadable_dir)

    def test_and_can_not_be_removed(self):
        with pytest.raises(OSError) as e:
            rm.remove_file2(self.fsx.fs, self.unreadable_dir)
        assert errno.errorcode[e.value.errno] == 'EACCES'
