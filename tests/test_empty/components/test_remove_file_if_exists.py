import pytest

from tests.support.fs_fixture import real_fs_fixture
from trashcli.fslib import rm
from trashcli.fslib.protocols.fs import Fs

fs = real_fs_fixture

@pytest.mark.slow
class TestRemoveFileIfExists:

    def test_it_fails_when_file_does_not_exists(self, fs):  # type: (Fs) -> None
        rm.remove_file_if_exists(fs, '/non/existing/path')
