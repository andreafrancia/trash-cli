import os

from trashcli.fslib.clean_move import clean_move
from trashcli.fslib.rm import remove_or_rmtree
from trashcli.restore.fs.protocols.path_reader_fs import PathReaderFs
from trashcli.restore.fs.protocols.restore_writer_fs import RestoreWriterFs
from trashcli.restore.trashed_file import TrashedFile


class Restorer:
    def __init__(self,
                 read_fs, # type: PathReaderFs
                 write_fs, # type: RestoreWriterFs
                 ):
        self.read_fs = read_fs
        self.write_fs = write_fs

    def restore_trashed_file(self,
                             trashed_file, # type: TrashedFile
                             overwrite, # type: bool
                             ):
        """Restore the file, overwriting the destination only when overwrite is set."""
        dest = trashed_file.original_location
        # lexists() also sees a dangling symlink, and a file must never be merged onto a directory.
        if self.read_fs.path_lexists(dest) and (
                not overwrite or self.read_fs.path_isdir(dest)):
            raise IOError(
                'Refusing to overwrite existing file "%s".' % os.path.basename(dest))
        self.write_fs.mkdirs(os.path.dirname(dest))
        clean_move(self.write_fs, trashed_file.original_file, dest)
        remove_or_rmtree(self.write_fs, trashed_file.info_file)
