"""Resolve which peripheral copies receive each declared interrupt."""

from __future__ import annotations

from regforge.finding import Finding, Severity
from regforge.ir import Interrupt
from regforge.naming import DimNaming
from regforge.resolution.base import Resolution


class InterruptResolution(Resolution):
    """A fixed interrupt stays on the first instance. A template applies to each copy."""

    def __init__(self, interrupt: Interrupt, pattern: str, labels: list[str]) -> None:
        self.interrupt = interrupt
        self.pattern = pattern
        self.labels = labels

    def applies_to(self, index: int) -> bool:
        return index == 0 or DimNaming.has_placeholder(self.interrupt.name)

    def findings(self) -> list[Finding]:
        if len(self.labels) < 2 or self.applies_to(1):
            return []
        first = DimNaming.expand(self.pattern, self.labels[0])
        others = ", ".join(DimNaming.expand(self.pattern, label) for label in self.labels[1:])
        irq = self.interrupt
        return [
            Finding(
                Severity.WARNING,
                f"{self.pattern}: interrupt '{irq.name}' (vector {irq.value}) has no %s -- "
                f"attached to {first} only; {others} have no vector of their own",
            )
        ]
