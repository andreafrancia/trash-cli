from six import StringIO

from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from trashcli.compat import TYPE_CHECKING
from trashcli.rm.main import RmFileSystemReaderImpl
from trashcli.rm.rm_cmd import RmCmd

if TYPE_CHECKING:
    from typing import List, MutableMapping
    from trashcli.fslib.protocols.fs import Fs


class RmUser:
    def __init__(self, fs, uid=123):  # type: (Fs, int) -> None
        self.environ = {}  # type: MutableMapping[str, str]
        self.fs = fs
        self.uid = uid
        self.stderr = ''
        self.volumes = FakeVolumesListing()

    def add_env(self, key, value):  # type: (str, str) -> None
        self.environ[key] = value

    def add_volume(self, volume):  # type: (str) -> None
        self.volumes.add_volume(volume)

    def run_rm(self, args):  # type: (List[str]) -> None
        stderr = StringIO()
        trash_cmd = RmCmd(environ=self.environ,
                          getuid=lambda: self.uid,
                          volumes_listing=self.volumes,
                          stderr=stderr,
                          file_reader=RmFileSystemReaderImpl(self.fs))
        trash_cmd.run(['trash-rm'] + args, uid=self.uid)

        self.stderr = stderr.getvalue()
