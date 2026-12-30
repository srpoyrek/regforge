"""Group and type requests from a peripheral template."""

from __future__ import annotations

from .dim import DimNaming


class PeripheralNaming:
    """Keep the group label independent of the requested type."""

    @staticmethod
    def group(group_name: str | None, pattern: str) -> str:
        return group_name or DimNaming.stem(pattern)

    @staticmethod
    def request(header: str | None, dim_name: str | None) -> str | None:
        return header or dim_name
