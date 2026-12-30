"""Single register widths and unpacked arrays."""

from regforge.geometry import register_address, register_span_bytes, register_span_units
from regforge.ir import Dim, Peripheral, Register


def test_span_excludes_padding_after_the_last_element():
    reg = Register("R", 2, size=32, dim=Dim(3, 5, array=True))
    assert register_address(Peripheral("P", 0x10), 2) == 0x12
    assert register_span_units(reg, 16) == 12
    assert register_span_bytes(reg, 16) == 24


def test_sub_word_and_unresolved_widths_preserve_stride():
    reg = Register("R", 0, size=8, dim=Dim(2, 3, array=True))
    assert register_span_bytes(reg, 16) == 7
    reg.size = None
    assert register_span_units(reg, 16) == 3
    assert register_span_bytes(reg, 16) == 6
