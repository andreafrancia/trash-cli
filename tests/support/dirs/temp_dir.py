from typing import Iterable

import pytest

from tests.support.dirs.my_path import MyPath
from trashcli.fslib.protocols.fs import Fs


@pytest.fixture
def temp_dir_fixture(fs):  # type: (Fs) -> Iterable[MyPath]
    temp_dir = make_temp_dir(fs)
    yield temp_dir
    temp_dir.clean_up()


def make_temp_dir(fs):  # type: (Fs) -> MyPath
    temp_from_os = fs.mkdtemp(suffix="_trash_cli_test")
    realpath_just_to_be_sure = fs.realpath(temp_from_os)
    return MyPath(realpath_just_to_be_sure, fs)
