import errno

import pytest

from tests.support.dirs.temp_dir import temp_dir_fixture
from tests.support.fs.unreadable import unreadable_fixture
from tests.support.fs_fixture import real_fs_fixture

fs = real_fs_fixture
temp_dir = temp_dir_fixture
unreadable = unreadable_fixture


@pytest.mark.slow
class TestMakeUnreadableFile:

    def test(self, fs, temp_dir, unreadable):
        path = temp_dir / "unreadable"
        fs.write_file(temp_dir / "unreadable", '')
        unreadable.make_unreadable(temp_dir / "unreadable")

        with pytest.raises((OSError, IOError)) as e:
            fs.read_file(path)

        assert errno.errorcode[e.value.errno] == 'EACCES'

