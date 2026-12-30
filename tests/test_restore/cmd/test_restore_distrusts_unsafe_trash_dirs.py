from tests.support.dates import date_at
from tests.support.put.fake_fs.fake_fs import FakeFs
from tests.support.trash_dirs.given_trash import \
    GivenTrash
from tests.support.user.restore_user import RestoreUser
from tests.test_restore.support.recording_logger import RecordingLogger
from trashcli.trash_dirs_scanner import skipped_because_not_own

HOME = '/home/user'
HOME_TRASH = '/home/user/.local/share/Trash'


class TestRestoreDistrustsUnsafeTrashDirs:
    def setup_method(self):
        self.fs = FakeFs()
        self.trash = GivenTrash(self.fs)
        self.trash.has_trashed_file(HOME + "/foo", HOME_TRASH,
                               date_at(2018, 1, 1), '')
        self.user = RestoreUser(environ={'HOME': HOME},
                                uid=123,
                                fs=self.fs,
                                version='1.0',
                                volumes=self.fs,
                                logger=RecordingLogger(),
                                cwd=HOME)

    def restore_output(self):
        return self.user.run_restore([]).output()

    def make_symlink_to_the_content_of(self, path):
        # the content of path is moved elsewhere and path becomes a symlink to it
        self.fs.shutil_move(path, '/elsewhere')
        self.fs.symlink('/elsewhere', path)

    def test_a_normal_home_trash_is_kept(self):
        assert HOME + "/foo" in self.restore_output()

    def test_a_symlinked_info_dir_is_skipped(self):
        self.make_symlink_to_the_content_of(HOME_TRASH + '/info')

        assert (self.restore_output() ==
                "No files trashed from current dir ('%s')\n" % HOME)

    def test_a_world_writable_files_dir_is_skipped(self):
        self.fs.chmod(HOME_TRASH + '/files', 0o777)

        assert (self.restore_output() ==
                "No files trashed from current dir ('%s')\n" % HOME)

    def test_the_reason_a_dir_is_skipped_is_reported(self):
        self.fs.chmod(HOME_TRASH + '/info', 0o777)

        self.user.run_restore([])

        assert self.user.logger.captured == [
            "WARN: TrashDir skipped because its info dir is world writable: %s"
            % HOME_TRASH]

    def test_the_trash_dirs_of_another_user_are_skipped(self):
        trash_dirs = ['/vol/.Trash/123', '/vol/.Trash-123']
        self.fs.add_volume('/vol')
        for trash_dir in trash_dirs:
            self.trash.has_trashed_file('bar', trash_dir, date_at(2018, 1, 1))
            self.fs.set_owner(trash_dir, 456)
        self.fs.set_sticky_bit('/vol/.Trash')

        result = self.user.run_restore(['trash-restore', '/'])

        assert 'bar' not in result.output()
        assert self.user.logger.captured == [
            'WARN: ' + skipped_because_not_own(d) for d in trash_dirs]
