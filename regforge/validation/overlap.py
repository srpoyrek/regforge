"""A shared run of positions and merging of adjacent runs."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Collision:
    """A run of positions that two claimants both occupy; ``first`` and ``last`` are included."""

    first: int
    last: int
    owners: tuple[str, str]


def merge(collisions: list[Collision]) -> list[Collision]:
    """Join the collisions of the same two claimants that touch or overlap into one run."""
    runs: list[Collision] = []
    for collision in sorted(collisions, key=lambda item: item.first):
        previous = runs[-1] if runs else None
        if (
            previous is not None
            and previous.owners == collision.owners
            and collision.first <= previous.last + 1
        ):
            previous.last = max(previous.last, collision.last)
        else:
            runs.append(Collision(collision.first, collision.last, collision.owners))
    return runs
