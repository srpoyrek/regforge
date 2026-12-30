"""Interrupt names on peripheral copies."""

from __future__ import annotations

from .dim import DimNaming


class InterruptNaming:
    """Spell a vector once resolution has assigned it to a peripheral copy."""

    @staticmethod
    def for_copy(name: str, label: str) -> str:
        return DimNaming.expand(name, label)
