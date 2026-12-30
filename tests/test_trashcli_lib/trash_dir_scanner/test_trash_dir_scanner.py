from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from tests.support.put.fake_fs.fake_fs import FakeFs
from tests.support.py2mock import Mock

from trashcli.fslib.protocols.path_is_dir import PathIsDir
from trashcli.lib.all_users_info_provider import AllUsersInfoProvider
from trashcli.lib.protocols.get_all_users import GetPwAll
from trashcli.lib.protocols.pwd_user import PwdUser
from trashcli.lib.single_user_info_provider import SingleUserInfoProvider
from trashcli.trash_dirs_scanner import (
    TopTrashDirRules, TrashDirsScanner, trash_dir_found,
    trash_dir_skipped_because_not_own)


class StubGetPwAll(GetPwAll):
    def get_pw_all(self):
        return [PwdUser('/home/me', 123), PwdUser('/home/alice', 456)]


class TestTrashDirScanner:
    def test_scan_trash_dirs(self):
        volumes_listing = FakeVolumesListing(['/vol', '/vol2'])
        user_info_provider = SingleUserInfoProvider()
        dir_checker = Mock(spec=PathIsDir)
        scanner = TrashDirsScanner(
            user_info_provider,
            volumes_listing=volumes_listing,
            top_trash_dir_rules=Mock(),
            dir_checker=dir_checker
        )

        dir_checker.path_isdir.return_value = True
        result = sorted(scanner.scan_trash_dirs({'HOME': '/home/user'}, 123))

        assert result == \
            [(trash_dir_found, ('/home/user/.local/share/Trash', '/')),
             (trash_dir_found, ('/vol/.Trash-123', '/vol')),
             (trash_dir_found, ('/vol2/.Trash-123', '/vol2'))]

    def test_only_the_own_home_trash_can_be_a_symlink(self):
        fs = FakeFs()
        for home in ['/home/me', '/home/alice']:
            fs.mkdirs(home + '/.local/share')
            fs.symlink('/elsewhere', home + '/.local/share/Trash')
        scanner = TrashDirsScanner(
            AllUsersInfoProvider(StubGetPwAll()),
            volumes_listing=FakeVolumesListing(),
            top_trash_dir_rules=TopTrashDirRules(fs),
            dir_checker=fs
        )

        result = list(scanner.scan_trash_dirs({}, 123))

        assert result == \
            [(trash_dir_found, ('/home/me/.local/share/Trash', '/')),
             (trash_dir_skipped_because_not_own,
              ('/home/alice/.local/share/Trash',))]
