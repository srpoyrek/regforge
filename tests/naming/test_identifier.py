"""Identifiers keep path boundaries until the target spells them."""

from regforge.naming import Identifier


def test_paths_retain_separators_and_parent():
    path = Identifier(("P",))
    nested = path.child("CH").child("CTRL")
    assert nested != path.child("CH_CTRL")
    assert str(nested) == "P.CH.CTRL"
    assert str(path) == "P"


def test_only_reserved_labels_are_placeholders():
    assert Identifier.is_placeholder("Reserved_12")
    assert not Identifier.is_placeholder("Reserved_BITS")
