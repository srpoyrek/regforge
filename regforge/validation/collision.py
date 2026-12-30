"""What every collision rule has in common: two claimants on the same part of a space."""

from __future__ import annotations

from abc import abstractmethod
from typing import ClassVar

from regforge.diagnostics import Finding, Rule, Severity

from .overlap import Collision as Collision
from .overlap import merge as merge


class CollisionValidation(Rule):
    """Check overlapping claims in a common coordinate space."""

    #: The word for one position in the space: ``bit``, ``offset``, ``value``, ``vector``.
    unit: ClassVar[str] = "position"
    #: How serious two claimants on one position are in this space.
    severity: ClassVar[Severity] = Severity.WARNING

    def __init__(self, owner: str | None, where: str) -> None:
        self.owner = owner
        self.where = where

    @abstractmethod
    def ranges(self) -> list[tuple[int, int]]:
        """The runs of positions the element occupies, each as ``(first, last)``, both included."""

    @staticmethod
    def write(position: int) -> str:
        """How a position is written in a message; decimal unless the space says otherwise."""
        return str(position)

    def collisions(self, other: CollisionValidation) -> list[Collision]:
        """Where this element and ``other`` occupy the same positions, joined into runs."""
        if self.owner is None or other.owner is None:
            return []
        found = []
        for first, last in self.ranges():
            for other_first, other_last in other.ranges():
                low, high = max(first, other_first), min(last, other_last)
                if low <= high:
                    found.append(Collision(low, high, (self.owner, other.owner)))
        return merge(found)

    def compare(self, other: CollisionValidation) -> list[Finding]:
        """Cross-verify this element with another: the same positions claimed by both."""
        return self.report(self.collisions(other))

    def report(self, collisions: list[Collision]) -> list[Finding]:
        """One finding for each collision, in the words of this space."""
        findings = []
        for collision in collisions:
            first, last = self.write(collision.first), self.write(collision.last)
            span = (
                f"{self.unit} {first} is"
                if collision.first == collision.last
                else f"{self.unit}s {first}..{last} are"
            )
            a, b = collision.owners
            findings.append(Finding(self.severity, f"{self.where}: {span} claimed by {a} and {b}"))
        return findings
