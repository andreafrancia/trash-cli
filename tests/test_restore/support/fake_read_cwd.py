from trashcli.restore.fs.protocols.read_cwd_fs import ReadCwdFs


class FakeReadCwdFs(ReadCwdFs):
    def __init__(self, cwd=None):
        self.cwd = cwd

    def chdir(self, path):  # type: (str) -> None
        self.cwd = path

    def getcwd_as_realpath(self):
        return self.cwd
