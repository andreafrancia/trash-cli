import pytest

from tests.support.fake_fs.fake_volumes_listing import FakeVolumesListing
from tests.support.fakes.fake_volume_of import FakeVolumeOfFs
from tests.support.fakes.fake_volumes2 import FakeVolumesFs2


class TestVolumes:
    @pytest.fixture
    def listing(self):
        return FakeVolumesListing()

    @pytest.fixture
    def volof(self):
        return FakeVolumeOfFs()

    @pytest.fixture
    def volof2(self):
        return FakeVolumesFs2("volume_of(%s)", [])

    def test_when_empty(self, listing):
        assert listing.list_volumes({}) == []

    def test_after_adding_a_volume(self, listing):
        listing.add_volume('/fake')

        assert listing.list_volumes({}) == ['/fake']

    def test_after_adding_two_volumes(self, listing):
        listing.add_volume('/vol1')
        listing.add_volume('/vol2')

        assert listing.list_volumes({}) == ['/vol1', '/vol2']

    def test_volume_of__without_volumes(self, volof):
        assert volof.volume_of('/fake') == '/'

    def test_volume_of__with_volumes(self, volof):
        volof.add_volume('/vol1')
        volof.add_volume('/vol2')

        assert volof.volume_of('/fake') == '/'
        assert volof.volume_of('/vol1/a') == '/vol1'
        assert volof.volume_of('/vol2/a') == '/vol2'
        assert volof.volume_of('/vol2') == '/vol2'
        assert volof.volume_of('/vol2/') == '/vol2'

    def test_volume_of2(self, volof2):
        volof2.set_volumes(['/vol1', '/vol2'])

        assert volof2.volume_of('/fake') == 'volume_of(/fake)'
        assert volof2.volume_of('/vol1/a') == 'volume_of(/vol1/a)'

        assert volof2.list_mount_points() == ['/vol1', '/vol2']

