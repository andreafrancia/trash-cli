import errno

import pytest

from trashcli.fslib import rm
from trashcli.fslib.protocols.fs import Fs
from tests.support.fs_fixture import real_fs_fixture, fsx_fixture
from tests.support.dirs.temp_dir import temp_dir_fixture

fs = real_fs_fixture
temp_dir = temp_dir_fixture
fsx = fsx_fixture

@pytest.mark.slow
class TestFileRemove2:
    def test_remove_file_fails_when_file_does_not_exists(
            self, fs):  # type: (Fs) -> None

        with pytest.raises(OSError) as e:
            rm.remove_file2(fs, '/non/existing/path')

        assert e.value.errno == errno.ENOENT
