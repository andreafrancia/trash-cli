# Copyright (C) 2011 Andrea Francia Trivolzio(PV) Italy
from tests.support.fs_fixture import FsFixture
from tests.support.put.fake_fs.fake_fs import FakeFs

from trashcli.lib.trash_dir_reader import TrashDirReader


class TestTrashDirReader:
    def setup_method(self):
        fs = FakeFs()
        self.fsx = FsFixture(fs)
        self.trash_dir = TrashDirReader(fs)

    def test(self):
        self.fsx.make_file('/info/foo.trashinfo')

        result = list(self.trash_dir.list_orphans('/'))

        assert [] == result

    def test2(self):
        self.fsx.make_file('/files/foo')

        result = list(self.trash_dir.list_orphans('/'))

        assert ['/files/foo'] == result
