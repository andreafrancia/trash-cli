import pytest

from tests.support.put.fake_fs.fake_fs import FakeFs
from tests.support.trash_dirs.given_trash import GivenTrash
from tests.support.trashinfo.parse_date import parse_date
from tests.support.user.restore_user import RestoreUser
from tests.test_restore.support.recording_logger import RecordingLogger


class TestRestoreMissingDeletionDate:
    def setup_method(self):
        self.fs = FakeFs()
        self.log_messages = []
        self.user = RestoreUser(environ={'HOME': '/home/user'},
                                uid=123,
                                fs=self.fs,
                                version='1.0',
                                volumes=self.fs,
                                logger=RecordingLogger(self.log_messages),
                                cwd='/')
        self.home_trash = '/home/user/.local/share/Trash'
        self.trash = GivenTrash(self.fs, home_trash=self.home_trash)
        self.trash.has_trashed_file('/new', self.home_trash,
                                    parse_date('2001-01-02'))
        self.trash.has_file(self.home_trash + '/info/no-date.trashinfo',
                            b'[Trash Info]\nPath=/no-date\n')
        self.trash.has_trashed_file('/old', self.home_trash,
                                    parse_date('2001-01-01'),
                                    'contents of old')

    @pytest.mark.parametrize('args', [[], ['--sort=date']])
    def test_it_is_listed_before_the_dated_files(self, args):
        res = self.user.run_restore(['trash-restore', '/'] + args)

        assert res.output() == ('   0 ????-??-?? ??:??:?? /no-date\n'
                                '   1 2001-01-01 00:00:00 /old\n'
                                '   2 2001-01-02 00:00:00 /new\n'
                                'No files were restored\n')
        assert self.log_messages == []

    def test_it_is_listed_when_sorting_by_path(self):
        res = self.user.run_restore(['trash-restore', '/', '--sort=path'])

        assert res.output() == ('   0 2001-01-02 00:00:00 /new\n'
                                '   1 ????-??-?? ??:??:?? /no-date\n'
                                '   2 2001-01-01 00:00:00 /old\n'
                                'No files were restored\n')

    def test_an_invalid_date_is_handled_like_a_missing_one(self):
        self.trash.has_file(self.home_trash + '/info/bad-date.trashinfo',
                            b'[Trash Info]\n'
                            b'Path=/bad-date\n'
                            b'DeletionDate=not a date\n')

        res = self.user.run_restore(['trash-restore', '/bad-date'])

        assert res.output() == ('   0 ????-??-?? ??:??:?? /bad-date\n'
                                'No files were restored\n')

    def test_the_other_files_can_be_restored(self):
        self.user.run_restore(['trash-restore', '/'], reply='1')

        assert self.fs.read_file('/old') == 'contents of old'
