# Copyright (C) 2009-2020 Andrea Francia Trivolzio(PV) Italy
from typing import Iterable

from trashcli.compat import Protocol


class MountPointListFs(Protocol):
    def list_mount_points(self):  # type: () -> Iterable[str]
        raise NotImplementedError()
