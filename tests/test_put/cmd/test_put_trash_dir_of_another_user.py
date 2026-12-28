import errno

import pytest
from six import StringIO

from tests.support.put.dummy_clock import FixedClock, jan_1st_2024
from tests.support.put.fake_fs.fake_fs import FakeFs
from tests.support.put.fake_random import FakeRandomInt
from tests.test_put.support.recording_backend import RecordingBackend
from trashcli.lib.my_input import HardCodedInput
from trashcli.put.main import make_cmd


class TestPutTrashDirOfAnotherUser:
    def setup_method(self):
        self.fs = FakeFs()
        self.stderr = StringIO()
        self.fs.touch('/foo')

    @pytest.mark.parametrize('part', ['', '/info', '/files'])
    def test_it_is_not_used(self, part):
        for trash_dir in ('/.Trash/123', '/.Trash-123'):
            self.make_trash_dir(trash_dir)
            self.fs.chown(trash_dir + part, 456)
        self.fs.set_sticky_bit('/.Trash')

        assert self.run_put('/foo') != 0

        assert self.fs.path_exists('/foo')
        for trash_dir in ('/.Trash/123', '/.Trash-123'):
            assert self.fs.listdir(trash_dir + '/files') == []
            assert self.fs.listdir(trash_dir + '/info') == []
            assert ('it or a dir in it belongs to another user: %s'
                    % trash_dir in self.stderr.getvalue())

    def test_the_next_trash_dir_is_used_instead(self):
        self.make_trash_dir('/.Trash/123')
        self.fs.set_sticky_bit('/.Trash')
        self.fs.chown('/.Trash/123', 456)

        assert self.run_put('/foo') == 0
        assert self.fs.listdir('/.Trash-123/files') == ['foo']

    def test_the_trashinfo_cannot_be_removed(self):
        self.make_trash_dir('/.Trash-123')
        self.fs.chown('/.Trash-123', 456)

        def forbidden(path):
            raise OSError(errno.EPERM, 'Operation not permitted', path)

        self.fs.remove = forbidden

        assert self.run_put('/foo') != 0
        assert self.fs.path_exists('/foo')

    def test_a_trash_dir_chosen_by_the_user_is_used(self):
        self.make_trash_dir('/shared')
        self.fs.chown('/shared', 456)

        assert self.run_put('--trash-dir', '/shared', '/foo') == 0

    def make_trash_dir(self, trash_dir):
        self.fs.mkdirs('/.Trash')
        self.fs.makedirs(trash_dir + '/info')
        self.fs.makedirs(trash_dir + '/files')

    def run_put(self, *args):
        cmd = make_cmd(clock=FixedClock(jan_1st_2024()), fs=self.fs,
                       user_input=HardCodedInput('y'),
                       randint=FakeRandomInt([]),
                       backend=RecordingBackend(self.stderr))
        return cmd.run_put(['trash-put', '-v'] + list(args), {}, 123)
