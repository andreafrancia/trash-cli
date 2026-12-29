from tests.support.fakes.fake_disk_partitions_fs import FakeDiskPartitionsFs
from trashcli.fstab.real.os_mount_points import os_mount_points


class TestOsMountPoints:
    def test_includes_gcsfuse_but_not_unknown_fuse_mounts(self, monkeypatch, tmpdir):
        disks = FakeDiskPartitionsFs()
        bucket = str(tmpdir.mkdir('bucket'))
        disks.add_virtual('bucket', bucket, 'fuse.gcsfuse')
        disks.add_virtual('other', str(tmpdir.mkdir('other')), 'fuse.unknown')
        monkeypatch.setattr('psutil.disk_partitions',
                            lambda all=False: disks.disk_partitions(all))

        assert list(os_mount_points()) == [bucket]
