import pytest
from six import StringIO

from tests.support.put.fake_fs.failing_fake_fs import FailingFakeFs
from tests.support.put.fake_random import FakeRandomInt
from tests.test_put.support.recording_backend import RecordingBackend
from tests.support.put.dummy_clock import FixedClock, jan_1st_2024
from trashcli.lib.my_input import HardCodedInput
from trashcli.put.main import make_cmd


class TestPutUndeletableFileIsNotCopied:
    """
    Covers the case seems_to_have_delete_permissions() cannot predict: the parent
    directory looks deletable (e.g. it has the sticky bit, like /tmp,
    where anyone can write/traverse but not delete another user's file),
    so the proactive check passes, yet the actual move still fails after
    already copying the file to the trash.
    """

    def setup_method(self):
        self.fs = FailingFakeFs()

    def test_a_file_that_cannot_be_removed_is_not_left_as_a_copy(self):
        self.fs.touch("/foo")
        # the move copies the file into the trash then fails to delete the original
        self.fs.fail_move_leaving_copy_on("/foo")

        self.run_cmd(['trash-put', '/foo'])

        assert self.fs.path_exists("/foo")
        assert self.fs.ls_aa('/.Trash-123/files') == []
        assert self.fs.ls_aa('/.Trash-123/info') == []

    @pytest.mark.parametrize("deleted, left", [
        ([], []), (["/foo/sub/file"], ["foo"])])
    def test_a_dir_is_left_as_a_copy_if_it_lost_files(self, deleted, left):
        def fail_after_copy(_, copy):
            self.fs.makedirs(copy + "/sub")
            self.fs.touch(copy + "/sub/file")
            for path in deleted:
                self.fs.remove(path)
            raise OSError("cannot delete everything")

        self.fs.makedirs("/foo/sub")
        self.fs.touch("/foo/sub/file")
        self.fs.fail_move_leaving_copy_on("/foo")  # not a rename
        self.fs.shutil_move = fail_after_copy

        self.run_cmd(['trash-put', '/foo'])

        assert self.fs.ls_aa('/.Trash-123/files') == left
        assert self.fs.ls_aa('/.Trash-123/info') == [
            name + '.trashinfo' for name in left]

    def run_cmd(self, args):
        randint = FakeRandomInt([])
        user_input = HardCodedInput('y')
        cmd = make_cmd(clock=FixedClock(jan_1st_2024()), fs=self.fs,
                       user_input=user_input, randint=randint,
                       backend=RecordingBackend(StringIO()))
        return cmd.run_put(args, {}, 123)
