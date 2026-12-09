from trashcli.compat import Protocol


class RestoreWriterFs(Protocol):
    def mkdirs(self, path):  # type: (str) -> None
        raise NotImplementedError

    def path_lexists(self, path):  # type: (str) -> bool
        raise NotImplementedError

    def remove(self, path):  # type: (str) -> None
        raise NotImplementedError

    def shutil_move(self, src, dst):  # type: (str, str) -> None
        raise NotImplementedError

    def shutil_rmtree(self, path):  # type: (str) -> None
        raise NotImplementedError
