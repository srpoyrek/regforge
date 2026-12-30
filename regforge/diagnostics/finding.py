"""One diagnostic associated with the device being processed."""

from __future__ import annotations

from dataclasses import dataclass

from .severity import Severity


@dataclass
class Finding:
    """A single consistency issue discovered in a device."""

    severity: Severity
    message: str

    def __str__(self) -> str:
        return f"{self.severity.value}: {self.message}"
