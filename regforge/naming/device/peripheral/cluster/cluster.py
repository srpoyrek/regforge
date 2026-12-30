"""Cluster type hints are separate from cluster member names."""

from __future__ import annotations

from ..dim import DimNaming


class ClusterNaming:
    """Copies share the name requested on their template."""

    @staticmethod
    def request(header: str | None, dim_name: str | None, pattern: str) -> str:
        return header or dim_name or DimNaming.stem(pattern)
