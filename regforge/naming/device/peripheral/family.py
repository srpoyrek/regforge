"""Identify related peripherals before assigning output types."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from regforge.ir import Peripheral


class FamilyNaming:
    """Follow the base chain and keep vendor requests separate from instance names."""

    @staticmethod
    def root(peripheral: Peripheral, by_name: dict[str, Peripheral]) -> Peripheral:
        """The peripheral at the top of this one's ``derivedFrom`` chain."""
        seen: set[str] = set()
        current = peripheral
        while current.derived_from is not None and current.derived_from in by_name:
            if current.name in seen:  # cycle guard
                break
            seen.add(current.name)
            current = by_name[current.derived_from]
        return current

    @staticmethod
    def key(peripheral: Peripheral, by_name: dict[str, Peripheral]) -> str:
        """The family a peripheral belongs to: chain root's groupName, else its name."""
        root = FamilyNaming.root(peripheral, by_name)
        return root.group_name or root.name

    @staticmethod
    def requested(source: Peripheral, fallback: str) -> str:
        """An explicit headerStructName or expanded dimName takes priority over the fallback."""
        return source.header_struct_name or fallback

    @staticmethod
    def keeper(groups: list[list[Peripheral]], key: str) -> int:
        """Prefer a matching instance, then the first group in stable size order."""
        return next(
            (
                i
                for i, group in enumerate(groups)
                if any(p.name.lower() == key.lower() for p in group)
            ),
            0,
        )
