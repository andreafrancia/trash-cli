import pytest

from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from tests.support.put.fake_fs.fake_fs import FakeFs
from trashcli.lib.user_info import UserInfo
from trashcli.lib.user_info_provider import UserInfoProvider
from trashcli.trash_dirs_scanner import TopTrashDirRules
from trashcli.trash_dirs_scanner import TrashDirsScanner
from trashcli.trash_dirs_scanner import trash_dir_found
from trashcli.trash_dirs_scanner import trash_dir_skipped_because_symlink


class TwoUsers(UserInfoProvider):
    def get_user_info(self, environ, uid):
        return [UserInfo(['/home/me/Trash'], 123),
                UserInfo(['/home/other/Trash'], 456)]


class TestSkipSymlinkedTrashDirs:
    def setup_method(self):
        self.fs = FakeFs()
        self.fs.makedirs('/vol/.Trash')
        self.fs.set_sticky_bit('/vol/.Trash')

    @pytest.mark.parametrize('linked', ['', '/info', '/files'])
    @pytest.mark.parametrize('trash_dir', [
        '/vol/.Trash/123', '/vol/.Trash-123', '/home/other/Trash'])
    def test_it_is_skipped(self, trash_dir, linked):
        self.make_trash_dir(trash_dir, linked)

        assert (trash_dir_skipped_because_symlink,
                (trash_dir,)) in self.scan()

    @pytest.mark.parametrize('trash_dir', [
        '/vol/.Trash/123', '/vol/.Trash-123', '/home/other/Trash'])
    def test_a_real_trash_dir_is_found(self, trash_dir):
        self.make_trash_dir(trash_dir, None)

        assert trash_dir in self.found()

    @pytest.mark.parametrize('linked', ['', '/info', '/files'])
    def test_the_home_trash_of_the_user_can_have_symlinks(self, linked):
        self.make_trash_dir('/home/me/Trash', linked)

        assert '/home/me/Trash' in self.found()

    def make_trash_dir(self, trash_dir, linked):
        self.fs.makedirs('/elsewhere')
        self.fs.mkdirs('/home/me')
        self.fs.mkdirs('/home/other')
        for sub_dir in ('', '/info', '/files'):
            if sub_dir == linked:
                self.fs.symlink('/elsewhere', trash_dir + sub_dir)
                break
            self.fs.makedirs(trash_dir + sub_dir)

    def scan(self):
        return list(TrashDirsScanner(
            TwoUsers(), FakeVolumesListing(['/vol']),
            TopTrashDirRules(self.fs), self.fs).scan_trash_dirs({}, 123))

    def found(self):
        return [args[0] for event, args in self.scan()
                if event == trash_dir_found]
