import pytest

from tests.support.fs.permissions import perms_to_int


class TestPermsToInt:
    @pytest.mark.parametrize('perms, expected', [
        ('rwxrwxrwx', 0o777),
        ('rwxr-xr-x', 0o755),
        ('rw-r--r--', 0o644),
        ('rw-------', 0o600),
        ('r--------', 0o400),
        ('-w-------', 0o200),
        ('--x------', 0o100),
        ('---------', 0o000),
    ])
    def test_nine_characters(self, perms, expected):
        assert perms_to_int(perms) == expected

    @pytest.mark.parametrize('perms, expected', [
        ('rwx', 0o700),
        ('r--', 0o400),
        ('-w-', 0o200),
        ('--x', 0o100),
        ('---', 0o000),
    ])
    def test_three_characters_describe_owner_bits_only(self, perms, expected):
        assert perms_to_int(perms) == expected

    def test_three_characters_are_same_as_padded_nine(self):
        assert perms_to_int('rwx') == perms_to_int('rwx------')

    @pytest.mark.parametrize('perms', [
        '',
        'r',
        'rw',
        'rwxr',
        'rwxr-x',
        'rwxr-xr-',
        'rwxr-xr-xx',
        'rwxrwxrwxx',
    ])
    def test_wrong_length_raises_value_error(self, perms):
        with pytest.raises(ValueError):
            perms_to_int(perms)

    @pytest.mark.parametrize('perms', [
        'rwa------',
        'rwX------',
        'rw?------',
        'rw ------',
        'rw.------',
        '0wx------',
        '777',
    ])
    def test_invalid_character_raises_value_error(self, perms):
        with pytest.raises(ValueError):
            perms_to_int(perms)

    @pytest.mark.parametrize('perms', [
        'wrx------',  # letters in the wrong order
        'rrr------',  # r in the group and other slots
        '-r-------',  # r in the second slot
        '--r------',  # r in the third slot
        'rwr------',  # r in the third slot of the first triplet
        'rxw------',  # w and x swapped
        'xwr------',
        'rwxxwxrwx',  # full string with letters in wrong slots
        'rwxrwxrwr',  # last slot must be x, w or -
        'xxxxxxxxx',  # x in a slot that only accepts r or -
        'rrrrrrrrr',
    ])
    def test_letter_in_wrong_position_raises_value_error(self, perms):
        with pytest.raises(ValueError):
            perms_to_int(perms)
