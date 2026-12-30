"""Register geometry in address units or bytes."""

from __future__ import annotations

from regforge.geometry.units import BITS_PER_BYTE, units_to_bytes
from regforge.ir import Peripheral, Register


def register_address(peripheral: Peripheral, offset: int) -> int:
    """Absolute register address in hardware units, with all parent offsets included."""
    return peripheral.base_address + offset


def element_bytes(register: Register) -> int:
    """Storage bytes for a single register, independent of the array stride."""
    return (register.size or 0) // BITS_PER_BYTE


def register_span_units(register: Register, address_unit_bits: int) -> int:
    """Address units through the final copy, including an unresolved width of zero."""
    if register.size is None:
        return register.dim.last_offset if register.dim else 0
    return register.span_in_units(address_unit_bits)


def register_span_bytes(register: Register, address_unit_bits: int) -> int:
    """Convert the stride independently so a sub-word register keeps its byte width."""
    offset = register.dim.last_offset if register.dim else 0
    return units_to_bytes(offset, address_unit_bits) + element_bytes(register)
