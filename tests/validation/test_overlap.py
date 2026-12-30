"""Adjacent intervals merge only for the same claimants."""

from regforge.validation.overlap import Collision, merge


def test_merge_keeps_distinct_owners():
    first = Collision(1, 2, ("A", "B"))
    second = Collision(3, 3, first.owners)
    third = Collision(4, 4, ("A", "C"))
    assert merge([second, first, third]) == [Collision(1, 3, first.owners), third]
