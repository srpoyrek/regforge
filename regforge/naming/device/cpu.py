"""Processor lookup names."""


class CpuNaming:
    """Normalize core IDs for lookup without rewriting a vendor's display name."""

    @staticmethod
    def lookup(name: str) -> str:
        return name.strip().upper()
