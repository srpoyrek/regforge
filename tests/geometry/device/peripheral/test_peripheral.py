"""Declared ranges and actual register extents have different uses."""

from regforge.geometry import peripheral_end_bytes, peripheral_ranges, peripheral_span_bytes
from regforge.ir import AddressBlock, Peripheral, Register


def test_separate_windows_and_register_beyond_last_block():
    peripheral = Peripheral(
        "P",
        16,
        registers=[Register("R", 12, size=32)],
        address_blocks=[AddressBlock(0, 2), AddressBlock(4, 2)],
    )
    assert peripheral_ranges(peripheral, 16) == [(32, 36), (40, 44)]
    assert peripheral_span_bytes(peripheral, 16) == 28
    assert peripheral_end_bytes(peripheral, 16) == 60


def test_no_windows_uses_registers_or_a_minimum_claim_of_one_byte():
    p = Peripheral("P", 4)
    assert peripheral_ranges(p, 16) == [(8, 9)]
    p.registers = [Register("R", 2, size=32)]
    assert peripheral_ranges(p, 16) == [(8, 16)]
