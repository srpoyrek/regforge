"""Layout entries identify reserved bytes and real storage."""

from regforge.layout import LayoutEntry


def test_windows_are_never_reserved_padding():
    gap = LayoutEntry(0, None, gap_bytes=4, size_bytes=4)
    window = LayoutEntry(4, None, buffer=True, size_bytes=4)
    assert gap.is_reserved and gap.label == "reserved"
    assert not window.is_reserved and window.label == "buffer"
