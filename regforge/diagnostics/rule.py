"""Base contract for operations that produce diagnostics."""

from __future__ import annotations

from abc import ABC, abstractmethod

from regforge.diagnostics.finding import Finding


class Rule(ABC):
    """Return the diagnostics for a decision or a consistency check."""

    @abstractmethod
    def findings(self) -> list[Finding]:
        """Every problem the element's rules find, errors and warnings."""

    def __str__(self) -> str:
        return "\n".join(str(finding) for finding in self.findings())
