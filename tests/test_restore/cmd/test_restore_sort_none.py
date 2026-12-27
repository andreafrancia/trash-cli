from tests.support.put.fake_fs.fake_fs import FakeFs
from tests.support.trash_dirs.given_trash import GivenTrash
from tests.support.trashinfo.parse_date import parse_date
from tests.support.user.restore_user import RestoreUser
from tests.test_restore.support.recording_logger import RecordingLogger


class TestRestoreSortNone:
    def setup_method(self):
        self.fs = FakeFs()
        self.user = RestoreUser(environ={'HOME': '/home/user'},
                                uid=123,
                                fs=self.fs,
                                version='1.0',
                                volumes=self.fs,
                                logger=RecordingLogger(),
                                cwd='/')
        self.trash = GivenTrash(self.fs)

    def test_it_lists_the_files_and_restores_the_chosen_one(self):
        self.trash.has_trashed_file('/foo', '/home/user/.local/share/Trash',
                                    parse_date('2001-01-01'),
                                    'contents of foo')

        res = self.user.run_restore(['trash-restore', '/', '--sort=none'],
                                    reply='0')

        assert res.output() == '   0 2001-01-01 00:00:00 /foo\n'
        assert self.fs.read_file('/foo') == 'contents of foo'

    def test_it_reports_when_there_are_no_files(self):
        res = self.user.run_restore(['trash-restore', '/', '--sort=none'])

        assert res.output() == "No files trashed from current dir ('/')\n"
