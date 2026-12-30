"""The rules of one bit of a register: who claims it, and how it compares with another bit."""

from __future__ import annotations

from collections.abc import Sequence

from regforge.diagnostics import Finding
from regforge.validation.collision import Collision, CollisionValidation, merge


class BitValidation(CollisionValidation):
    """One bit of a register, as the rules see it."""

    unit = "bit"

    def __init__(self, position: int, owner: str | None, where: str) -> None:
        super().__init__(owner, where)
        self.position = position

    def ranges(self) -> list[tuple[int, int]]:
        """The one position the bit occupies."""
        return [(self.position, self.position)]

    def findings(self) -> list[Finding]:
        """What is wrong with this bit alone: nothing yet; its rules compare it with another."""
        return []

    @staticmethod
    def compare_all(left: Sequence[BitValidation], right: Sequence[BitValidation]) -> list[Finding]:
        """Compare two lists of bits, pairing the ones at one position."""
        by_position = {bit.position: bit for bit in right}
        collisions: list[Collision] = []
        for bit in left:
            other = by_position.get(bit.position)
            if other is not None:
                collisions += bit.collisions(other)
        return left[0].report(merge(collisions)) if collisions else []
