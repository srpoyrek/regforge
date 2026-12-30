"""Scope rules for declarations and generated names."""

import pytest

from regforge.naming import NameScope


def test_numbering_skips_literals_and_honours_the_chosen_key():
    scope = NameScope(["DR", "DR_2"], key=str.upper)
    assert scope.allocate("dr") == "dr_3"
    assert scope.allocate("DR") == "DR_4"
    assert NameScope(["DR"]).allocate("dr") == "dr"


def test_duplicates_report_the_original_position_each_time():
    assert list(NameScope.duplicates([("R", 0), ("r", 4), ("R", 8), ("R", 12)])) == [
        ("R", 0, 8),
        ("R", 0, 12),
    ]


def test_a_convention_that_discards_suffixes_cannot_loop_forever():
    scope = NameScope(["R"], key=lambda name: name.split("_")[0])
    with pytest.raises(ValueError, match="numeric suffixes"):
        scope.allocate("R")
