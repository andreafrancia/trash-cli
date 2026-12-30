# Copyright (C) 2011-2022 Andrea Francia Bereguardo(PV) Italy
from tests.support.dates import jan_11_2001
from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from six import StringIO

from tests.support.fakes.stub_volume_of import StubVolumeOfFs
from tests.support.fs_fixture import FsFixture
from trashcli.empty.empty_cmd import EmptyCmd
from trashcli.trash_dirs_scanner import skipped_because_not_own
from tests.support.put.fake_fs.fake_fs import FakeFs


class TestEmptyCmdFakeWithMultipleVolumesFs:
    def setup_method(self):
        self.fs = FakeFs()
        self.temp_dir = '/tmp'
        self.top_dir = self.temp_dir + '/topdir'
        self.fsx = FsFixture(self.fs)
        self.volumes_listing = FakeVolumesListing([self.top_dir])
        self.fsx.require_empty_dir(self.top_dir)
        self.environ = {}
        self.err = StringIO()
        self.empty_cmd = EmptyCmd(
            argv0='trash-empty',
            out=StringIO(),
            err=self.err,
            fs=self.fs,
            volumes_listing=self.volumes_listing,
            now=jan_11_2001,
            version='unused',
            volumes=StubVolumeOfFs(),
        )

    def test_it_removes_trashinfos_from_method_1_dir(self):
        self.fsx.make_proper_top_trash_dir(self.top_dir + '/.Trash')
        self.fsx.make_empty_file(self.top_dir + '/.Trash/123/info/foo.trashinfo')

        self.empty_cmd.run_cmd([], self.environ, uid=123)

        assert not self.fs.path_exists(
            self.top_dir + '/.Trash/123/info/foo.trashinfo')

    def test_it_removes_trashinfos_from_method_2_dir(self):
        self.fsx.make_empty_file(self.top_dir + '/.Trash-123/info/foo.trashinfo')

        self.empty_cmd.run_cmd([], self.environ, uid=123)

        assert not self.fs.path_exists(
            self.top_dir + '/.Trash-123/info/foo.trashinfo')

    def test_it_skips_the_trash_dir_of_another_user(self):
        trash_dir = self.top_dir + '/.Trash-123'
        self.fsx.make_empty_file(trash_dir + '/info/foo.trashinfo')
        self.fs.set_owner(trash_dir, 456)

        self.empty_cmd.run_cmd([], self.environ, uid=123)

        assert self.fs.path_exists(trash_dir + '/info/foo.trashinfo')
        assert self.err.getvalue() == (
            'trash-empty: %s\n' % skipped_because_not_own(trash_dir))

    def test_it_removes_trashinfo_from_specified_trash_dir(self):
        self.fsx.make_empty_file(self.temp_dir + '/specified/info/foo.trashinfo')

        self.empty_cmd.run_cmd(['--trash-dir', self.temp_dir + '/specified'],
                               self.environ, uid=123)

        assert not self.fs.path_exists(
            self.temp_dir + '/specified/info/foo.trashinfo')
