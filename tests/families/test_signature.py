"""Hardware signatures are independent of target type spelling."""

from regforge.families import layout_signature
from regforge.ir import Peripheral, Register


def test_requested_type_name_does_not_change_layout():
    first = Peripheral("A", 0, registers=[Register("R", 0, size=32)])
    second = Peripheral("B", 4, registers=[Register("R", 0, size=32)], header_struct_name="Other")
    assert layout_signature(first) == layout_signature(second)
    second.registers[0].size = 16
    assert layout_signature(first) != layout_signature(second)
