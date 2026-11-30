from tests.support.fakes.fake_is_mount import FakeIsMount


class TestFakeIsMount:
    def setup_method(self):
        self.ismount = FakeIsMount([])

    def test_by_default_root_is_mount(self):

        assert self.ismount.is_mount('/')

    def test_any_non_added_mount_point__is_not_mount(self):

        assert not self.ismount.is_mount('/any/other')

    def test_accept_fake_mount_point(self):
        self.ismount = FakeIsMount(['/fake-vol'])

        assert self.ismount.is_mount('/fake-vol')

    def test_other_still_are_not_mounts(self):
        self.ismount = FakeIsMount(['/fake-vol'])

        assert not self.ismount.is_mount('/other')

    def test_dont_get_confused_by_trailing_slash1(self):
        self.ismount = FakeIsMount(['/fake-vol'])

        assert self.ismount.is_mount('/fake-vol/')

    def test_dont_get_confused_by_trailing_slash2(self):
        self.ismount = FakeIsMount(['/fake-vol/'])

        assert self.ismount.is_mount('/fake-vol')

    def test_dont_get_confused_by_trailing_slash3(self):
        self.ismount = FakeIsMount([])
        self.ismount.add_mount_point('/fake-vol/')

        assert self.ismount.is_mount('/fake-vol')

    def test__with_multiple_mount_points__recognize_both(self):
        self.ismount = FakeIsMount(['/vol1', '/vol2'])

        assert self.ismount.is_mount('/vol1')
        assert self.ismount.is_mount('/vol2')
        assert not self.ismount.is_mount('/other')


    def test__should_handle_relative_volumes(self):
        ismount = FakeIsMount(['fake-vol'])

        assert ismount.is_mount('fake-vol')
