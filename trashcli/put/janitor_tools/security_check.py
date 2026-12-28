from trashcli.put.core.candidate import Candidate
from trashcli.put.core.check_type import NoCheck, TopTrashDirCheck, \
    AltTopTrashDirCheck
from trashcli.put.core.either import Either, Right, Left
from trashcli.put.core.failure_reason import FailureReason, LogContext


class SecurityCheck:

    def __init__(self, fs):
        self.fs = fs

    def check_trash_dir_is_secure(self,
                                  candidate,  # type: Candidate
                                  ):  # type: (...) -> Either[None, FailureReason]
        for sub_dir in (candidate.info_dir(), candidate.files_dir()):
            if self.fs.path_lexists(sub_dir) and self.fs.is_symlink(sub_dir):
                return Left(TrashDirIsNotSecureBecauseSymLink())
        if candidate.check_type == NoCheck:
            return Right(None)
        if self.fs.is_symlink(candidate.norm_path()):
            return Left(TrashDirIsSymLink())
        if candidate.check_type == AltTopTrashDirCheck:
            return Right(None)
        if candidate.check_type == TopTrashDirCheck:
            parent = candidate.parent_dir()
            if not self.fs.path_lexists(parent):
                return Left(TrashDirDoesNotHaveParent())
            if not self.fs.path_isdir(parent):
                return Left(TrashDirCannotBeCreatedBecauseParentIsFile())
            if self.fs.is_symlink(parent):
                return Left(TrashDirIsNotSecureBecauseSymLink())
            if not self.fs.has_sticky_bit(parent):
                return Left(TrashDirIsNotSecureBecauseNotSticky())
            return Right(None)
        raise Exception("Unknown check type: %s" % candidate.check_type)

    def check_trash_dir_owner(self,
                              candidate,  # type: Candidate
                              trashinfo_path,  # type: str
                              ):  # type: (...) -> Either[None, FailureReason]
        if candidate.check_type == NoCheck:
            return Right(None)
        # the new trashinfo has the owner that this volume gives to our files
        owner = self.fs.owner_of(trashinfo_path)
        for path in (candidate.norm_path(),
                     candidate.info_dir(), candidate.files_dir()):
            if self.fs.owner_of(path) != owner:
                return Left(TrashDirOfAnotherUser())
        return Right(None)


class TrashDirIsSymLink(FailureReason):
    def log_entries(self, context):  # type: (LogContext) -> str
        return "trash dir is insecure, it should not be a symlink: %s" % (
            context.trash_dir_norm_path())


class TrashDirOfAnotherUser(FailureReason):
    def log_entries(self, context):  # type: (LogContext) -> str
        return ("trash dir is insecure, "
                "it or a dir in it belongs to another user: %s" % (
                    context.trash_dir_norm_path()))


class TrashDirDoesNotHaveParent(FailureReason):
    def log_entries(self, context):  # type: (LogContext) -> str
        return trash_dir_parent_problem(context, (
            "trash dir cannot be created because its parent does not exists"))


class TrashDirCannotBeCreatedBecauseParentIsFile(FailureReason):
    def log_entries(self, context):  # type: (LogContext) -> str
        return trash_dir_parent_problem(context, (
            "trash dir cannot be created as its parent is a file instead of being a directory"))


class TrashDirIsNotSecureBecauseSymLink(FailureReason):
    def log_entries(self, context):  # type: (LogContext) -> str
        return trash_dir_parent_problem(context, (
            "trash dir is insecure, its parent should not be a symlink"))


class TrashDirIsNotSecureBecauseNotSticky(FailureReason):
    def log_entries(self, context):  # type: (LogContext) -> str
        return trash_dir_parent_problem(context, (
            "trash dir is insecure, its parent should be sticky"))


def trash_dir_parent_problem(context,  # type: LogContext
                             message,  # type: str
                             ):  # type: (...) -> str
    return "%s, trash-dir: %s, parent: %s" % (
        message,
        context.trash_dir_norm_path(),
        context.candidate.parent_dir())
