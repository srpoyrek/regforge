"""Conversions between hardware address units and bytes."""

from __future__ import annotations

BITS_PER_BYTE = 8


ADDRESS_LIMIT = 1 << 32


def units_to_bytes(units: int, address_unit_bits: int) -> int:
    """Convert an address-unit count to bytes."""
    return units * address_unit_bits // BITS_PER_BYTE
