"""Peripheral extents including declared memory windows."""

from __future__ import annotations

from regforge.geometry.units import units_to_bytes
from regforge.ir import Peripheral

from .cluster.cluster import block_end


def registers_end(peripheral: Peripheral, address_unit_bits: int) -> int:
    """Byte offset immediately after the last register or cluster element."""
    return block_end(peripheral, address_unit_bits, in_bytes=True)


def peripheral_ranges(peripheral: Peripheral, address_unit_bits: int) -> list[tuple[int, int]]:
    """Absolute half-open byte ranges for overlap detection, excluding gaps between blocks."""
    base = units_to_bytes(peripheral.base_address, address_unit_bits)
    if not peripheral.address_blocks:
        return [(base, base + max(registers_end(peripheral, address_unit_bits), 1))]
    intervals = []
    for block in peripheral.address_blocks:
        start = base + units_to_bytes(block.offset, address_unit_bits)
        intervals.append((start, start + units_to_bytes(block.size, address_unit_bits)))
    return intervals


def peripheral_span_bytes(peripheral: Peripheral, address_unit_bits: int) -> int:
    """Size to the furthest register, cluster or address block, measured from the base."""
    span = registers_end(peripheral, address_unit_bits)
    for block in peripheral.address_blocks:
        span = max(span, units_to_bytes(block.offset + block.size, address_unit_bits))
    return span


def peripheral_end_bytes(peripheral: Peripheral, address_unit_bits: int) -> int:
    """First absolute byte address beyond the peripheral."""
    base = units_to_bytes(peripheral.base_address, address_unit_bits)
    return base + peripheral_span_bytes(peripheral, address_unit_bits)
