# Copyright (C) 2011-2022 Andrea Francia Bereguardo(PV) Italy
from tests.support.put.fake_fs.fake_fs import FakeFs
from trashcli.put.describer import Describer


class TestDescriber:
    def setup_method(self):
        self.fs = FakeFs()
        self.describer = Describer(self.fs)

    def test_on_directories(self):
        self.fs.mkdir('a-dir')

        assert "directory" == self.describer.describe('.')
        assert "directory" == self.describer.describe("..")
        assert "directory" == self.describer.describe('a-dir')

    def test_on_dot_directories(self):
        self.fs.mkdir('a-dir')

        assert "'.' directory" == self.describer.describe("a-dir/.")
        assert "'.' directory" == self.describer.describe("./.")

    def test_on_dot_dot_directories(self):
        self.fs.mkdir('a-dir')

        assert "'..' directory" == self.describer.describe("./..")
        assert "'..' directory" == self.describer.describe("a-dir/..")

    def test_name_for_regular_files_non_empty_files(self):
        self.fs.write_file("non-empty", "contents")

        assert "regular file" == self.describer.describe("non-empty")

    def test_name_for_empty_file(self):
        self.fs.write_file("empty")

        assert "regular empty file" == self.describer.describe("empty")

    def test_name_for_symbolic_links(self):
        self.fs.symlink("nowhere", "/symlink")

        assert "symbolic link" == self.describer.describe("symlink")

    def test_name_for_non_existent_entries(self):

        assert "non existent" == self.describer.describe('non-existent')

    def test_name_for_file_in_unsearchable_000_dir(self):
        self.fs.mkdir('locked')
        self.fs.write_file('locked/file', 'contents')
        self.fs.chmod('locked', 0o000)

        assert self.describer.describe('locked/file') == "non existent"  # BAD value should be "not accessible"
        assert self.describer.describe('locked/sub/file') == "non existent"  # BAD value should be "not accessible"

    def test_name_for_file_in_unsearchable_600_dir(self):
        self.fs.mkdir('locked')
        self.fs.write_file('locked/file', 'contents')
        self.fs.chmod('locked', 0o600)

        assert self.describer.describe('locked/file') == "non existent"  # BAD value should be "not accessible"

    def test_name_for_unsearchable_dir_itself(self):
        self.fs.mkdir('locked')
        self.fs.chmod('locked', 0o000)

        assert "directory" == self.describer.describe('locked')

    def test_name_for_symlink_pointing_into_unsearchable_dir(self):
        self.fs.mkdir('locked')
        self.fs.write_file('locked/file', 'contents')
        self.fs.symlink('/locked/file', '/symlink')
        self.fs.chmod('locked', 0o000)

        assert "symbolic link" == self.describer.describe('symlink')
