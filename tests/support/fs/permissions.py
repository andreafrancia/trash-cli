def perms_to_int(perms):
    """Convert an ``ls -l`` style permission string to an int mode.

    Accepts either the 9-character form (``"rwxr-xr-x"``) or the 3-character
    form (``"rwx"``), which describes the owner bits only and is padded with
    ``"------"``. Only ``r``, ``w``, ``x`` and ``-`` are allowed, and each
    letter must sit in its own position (``r`` in the first slot of a triplet,
    ``w`` in the second, ``x`` in the third).

    Raises ValueError for any other length, character or misplaced letter.
    """
    if len(perms) == 3:
        perms = perms + '------'
    if len(perms) != 9:
        raise ValueError(
            'expected 3 or 9 characters, got %d' % len(perms))
    mode = 0
    for i, ch in enumerate(perms):
        if ch == '-':
            continue
        if ch not in 'rwx':
            raise ValueError('invalid character %r' % ch)
        if ch != 'rwx'[i % 3]:
            raise ValueError(
                'character %r not allowed at position %d' % (ch, i))
        mode |= 1 << (8 - i)
    return mode
