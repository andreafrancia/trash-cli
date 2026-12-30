import os.path
from typing import NamedTuple

from trashcli.fslib.rm import remove_or_rmtree
from trashcli.put.core.either import Either
from trashcli.put.core.either import Left
from trashcli.put.core.either import Right
from trashcli.put.core.failure_reason import FailureReason
from trashcli.put.core.failure_reason import LogContext
from trashcli.fslib.protocols.fs import Fs
from trashcli.put.janitor_tools.info_file_persister import TrashedFile


class UnableToMoveFileToTrash(NamedTuple('UnableToMoveFileToTrash', [
    ('error', Exception),
]), FailureReason):
    def log_entries(self, context):  # type: (LogContext) -> str
        return "failed to move %s in %s: %s" % (
            context.trashee_path,
            context.files_dir(),
            self.error,
        )


class PutTrashDir:
    def __init__(self,
                 fs,  # type: Fs
                 ):
        self.fs = fs

    def try_trash(self,
                  path,  # type: str
                  paths,  # type: TrashedFile
                  ):  # type: (...) -> Either[None, FailureReason]
        try:
            move_file(self.fs, path, paths.backup_copy_path)
            return Right(None)
        except (IOError, OSError) as error:
            if has_lost_files(self.fs, path, paths.backup_copy_path):
                error = OSError("%s, the deleted files are in the trash" % error)
                return Left(UnableToMoveFileToTrash(error))
            # seems_to_have_delete_permissions() is only a best-effort prediction (it
            # cannot see sticky bits, ancestor permissions, ACLs, or races);
            # the move can still copy the file before failing to delete the
            # original, so drop the copy here to guarantee no unremovable
            # file is left in the trash.
            if self.fs.path_lexists(paths.backup_copy_path):
                remove_or_rmtree(self.fs, paths.backup_copy_path)
            remove_or_rmtree(self.fs, paths.trashinfo_path)
            unable = UnableToMoveFileToTrash(error) # type: FailureReason
            return Left(unable)


def has_lost_files(fs, original, copy):  # type: (Fs, str, str) -> bool
    # a dir can be partly deleted before the move fails
    return fs.path_isdir(copy) and any(
        not fs.path_lexists(os.path.join(
            original, os.path.relpath(parent, copy), name))
        for parent, dirs, files in fs.walk_no_follow(copy)
        for name in dirs + files)


def move_file(fs,  # type: Fs
              src, # type: str
              dest, # type: str
              ):
    # Using nornpath allow to delete symlink to a dir even if the are
    # specified with traling slash
    fs.shutil_move(os.path.normpath(src), dest)
