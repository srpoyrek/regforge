"""Declared register blocks and the size asserted for a struct."""

from __future__ import annotations

from regforge.geometry import peripheral_span_bytes
from regforge.ir import AddressBlock, Peripheral


def struct_block(peripheral: Peripheral) -> AddressBlock | None:
    """The single ``registers`` block that defines the struct's size, or ``None``."""
    blocks = [block for block in peripheral.address_blocks if block.holds_registers]
    if len(blocks) != 1:
        return None
    block = blocks[0]
    if block.offset != 0 or block.size <= 0:
        return None
    return block


def asserted_struct_size(peripheral: Peripheral, address_unit_bits: int) -> int | None:
    """The struct size (bytes) to static-assert from the addressBlock, or ``None``."""
    block = struct_block(peripheral)
    if block is None:
        return None
    return peripheral_span_bytes(peripheral, address_unit_bits)
