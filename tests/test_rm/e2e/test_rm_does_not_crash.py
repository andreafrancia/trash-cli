import pytest

from tests.support.dirs.temp_dir import temp_dir_fixture_class
from tests.support.fs_fixture import real_fs_fixture_class
from tests.support.run.run_command import run_command

fs = real_fs_fixture_class
temp_dir = temp_dir_fixture_class


@pytest.fixture(scope='class')
def trash_rm_execution(temp_dir):
    return run_command(
        temp_dir, "trash-rm", [],
        env={
            'XDG_DATA_HOME': temp_dir / 'XDG_DATA_HOME',
            'TRASH_VOLUMES': ':',
        })


class TestRmDoesNotCrash:

    def test_exit_code__is_not_zero(self, trash_rm_execution):
        assert trash_rm_execution.exit_code == 8

    def test_stderr__shows_usage(self, trash_rm_execution):
        assert trash_rm_execution.stderr.startswith(
            "Usage:")

    def test_stdout__is_empty(self, trash_rm_execution):
        assert trash_rm_execution.stdout == ""
