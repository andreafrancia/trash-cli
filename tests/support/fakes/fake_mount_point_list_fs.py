# Copyright (C) 2009-2020 Andrea Francia Trivolzio(PV) Italy
from typing import Iterable

from trashcli.fstab.protocols.mount_point_list_fs import MountPointListFs


class FakeMountPointListFs(MountPointListFs):
    def __init__(self, mount_points):
        self.mount_points = mount_points

    def set_mount_points(self, mount_points):
        self.mount_points = mount_points

    def list_mount_points(self):  # type: () -> Iterable[str]
        return self.mount_points
