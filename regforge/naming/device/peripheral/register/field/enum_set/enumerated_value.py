"""Enumerated value names inside one set."""

from __future__ import annotations

from regforge.naming.identifier import Identifier


class EnumeratedValueNaming:
    """Exclude reserved entries from duplicate-name checks."""

    @staticmethod
    def key(name: str) -> str | None:
        return None if Identifier.is_placeholder(name) else name
