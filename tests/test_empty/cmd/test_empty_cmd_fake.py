# Copyright (C) 2011-2022 Andrea Francia Bereguardo(PV) Italy
from six import StringIO

from tests.support.put.fake_fs.fake_fs import FakeFs
from tests.support.trash_dirs.given_trash import GivenTrash
from trashcli.empty.empty_cmd import EmptyCmd
from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing


class TestTrashEmptyCmdFake:
    def setup_method(self):
        self.fs = FakeFs()
        self.trash = GivenTrash(self.fs)
        self.err = StringIO()
        self.out = StringIO()
        self.environ = {'XDG_DATA_HOME': '/xdg'}
        self.empty = EmptyCmd(
            argv0='trash-empty',
            out=self.out,
            err=self.err,
            fs=self.fs,
            volumes_listing=FakeVolumesListing(),
            now=None,
            version='unused',
            volumes=self.fs
        )
        self.trash.has_file('/xdg/Trash/info/pippo.trashinfo')
        self.trash.has_file('/xdg/Trash/files/pippo')

    def test(self):
        self.empty.run_cmd([], self.environ, uid=123)

        assert self.fs.listdir('/xdg/Trash/files') == []
        assert self.fs.listdir('/xdg/Trash/info') == []

    def test_it_removes_a_dir_without_write_permission(self):
        self.trash.has_file('/xdg/Trash/files/read-only/file')
        self.fs.chmod('/xdg/Trash/files/read-only', 0o500)

        self.empty.run_cmd([], self.environ, uid=123)

        assert self.fs.listdir('/xdg/Trash/files') == []

    def test_with_dry_run(self):
        self.empty.run_cmd(['--dry-run'], self.environ, uid=123)

        assert self.fs.listdir('/xdg/Trash/files') == ['pippo']
        assert self.fs.listdir('/xdg/Trash/info') == ['pippo.trashinfo']
        assert self.out.getvalue() == \
               'would remove /xdg/Trash/files/pippo\n' \
               'would remove /xdg/Trash/info/pippo.trashinfo\n'
