from typing import Iterable

from tests.support.dirs.my_path import MyPath
from tests.support.fixtures import make_fixture
from trashcli.fslib.protocols.fs import Fs


def _temp_dir_fixture_raw(fs):  # type: (Fs) -> Iterable[MyPath]
    temp_dir = make_temp_dir(fs)
    yield temp_dir
    temp_dir.clean_up()

temp_dir_fixture = make_fixture(_temp_dir_fixture_raw, scope='function')
temp_dir_fixture_class = make_fixture(_temp_dir_fixture_raw, scope='class')


def make_temp_dir(fs):  # type: (Fs) -> MyPath
    temp_from_os = fs.mkdtemp(suffix="_trash_cli_test")
    realpath_just_to_be_sure = fs.realpath(temp_from_os)
    return MyPath(realpath_just_to_be_sure, fs)
