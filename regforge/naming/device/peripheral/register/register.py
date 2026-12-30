"""Register names within a peripheral or cluster."""

from __future__ import annotations

from ..dim import DimNaming


class RegisterNaming:
    """Resolve display labels separately from the hardware name."""

    @staticmethod
    def affix(name: str, before: str, after: str) -> str:
        return f"{before}{name}{after}"

    @staticmethod
    def display(template: str, label: str | None = None) -> str:
        return DimNaming.bare(template) if label is None else DimNaming.expand(template, label)
