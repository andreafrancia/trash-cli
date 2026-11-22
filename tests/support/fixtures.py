import pytest

from typing import Callable, Any
from trashcli.compat import Literal

ScopeName = Literal["session", "package", "module", "class", "function"]

def make_fixture(func, scope='function'):
    # type: (Callable[..., Any], ScopeName) -> Any
    return pytest.fixture(scope=scope)(func)
