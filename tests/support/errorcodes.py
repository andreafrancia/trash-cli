import errno
from trashcli.compat import TYPE_CHECKING

if TYPE_CHECKING:
    from pytest import ExceptionInfo


def error_code(excinfo):  # type: (ExceptionInfo) -> str
    return errno.errorcode[excinfo.value.errno]
