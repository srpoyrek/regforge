"""Device names and their peripheral scope."""

from __future__ import annotations


class DeviceNaming:
    """Use a stable root for devices missing a name."""

    @staticmethod
    def name(declared: str | None) -> str:
        return declared or "device"
