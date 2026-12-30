"""Inheritance keeps zero-valued settings."""

from regforge.resolution.inheritance import _first


def test_only_absent_properties_fall_through():
    assert _first(None, 0, 42) == 0
    assert _first(None, None) is None
