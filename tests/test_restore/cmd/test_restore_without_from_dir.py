import pytest

from tests.support.put.fake_fs.fake_fs import FakeFs
from tests.support.restore.restore_user import RestoreUser
from tests.test_restore.support.recording_logger import RecordingLogger


class TestRestoreWithoutFromDir:
    def setup_method(self):
        self.user = RestoreUser(environ={'HOME': '/home/user'},
                                uid=123,
                                fs=FakeFs(),
                                version='1.0',
                                volumes=FakeFs(),
                                logger=RecordingLogger([]),
                                cwd=None)

    def test_restore_without_specifying_from_dir_does_not_crash(self):
        with pytest.raises(ValueError) as excinfo:
            self.user.run_restore([], from_dir=None)

        assert str(excinfo.value).startswith("Please specify 'from_dir' or 'cwd'")


