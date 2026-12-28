import pytest

from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from tests.support.put.fake_fs.fake_fs import FakeFs
from trashcli.lib.user_info import UserInfo
from trashcli.lib.user_info_provider import UserInfoProvider
from trashcli.trash_dirs_scanner import TopTrashDirRules
from trashcli.trash_dirs_scanner import TrashDirsScanner


class TwoUsers(UserInfoProvider):
    def get_user_info(self, environ, uid):
        return [UserInfo(['/home/me/Trash'], 123),
                UserInfo(['/home/other/Trash'], 456)]


class TestTrashDirBase:
    @pytest.mark.parametrize('trash_dir, base', [
        ('/vol/.Trash/123', '/vol'), ('/vol/.Trash-123', '/vol'),
        ('/home/other/Trash', '/home/other'), ('/home/me/Trash', None)])
    def test_it_is_out_of_reach_for_other_users(self, trash_dir, base):
        fs = FakeFs()
        fs.makedirs('/vol/.Trash')
        fs.set_sticky_bit('/vol/.Trash')
        fs.makedirs(trash_dir)

        events = TrashDirsScanner(
            TwoUsers(), FakeVolumesListing(['/vol']),
            TopTrashDirRules(fs), fs).scan_trash_dirs({}, 123)

        assert [args.base for event, args in events
                if args[0] == trash_dir] == [base]
