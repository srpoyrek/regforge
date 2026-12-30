"""Names of enumerated sets."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from regforge.ir import EnumSet


class EnumSetNaming:
    """Keep the declaration name distinct from the vendor's optional type hint."""

    @staticmethod
    def label(group: EnumSet) -> str:
        return group.name or f"the {group.usage.value} set"

    @staticmethod
    def requested(group: EnumSet) -> str | None:
        return group.name or group.header_enum_name
