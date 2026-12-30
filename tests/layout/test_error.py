"""An impossible layout identifies the offending member."""

import pytest

from regforge.ir import Peripheral, Register
from regforge.layout import LayoutError, peripheral_layout


def test_overlapping_registers_are_rejected_by_name():
    p = Peripheral("P", 0, registers=[Register("A", 0, size=32), Register("B", 2, size=32)])
    with pytest.raises(LayoutError, match=r"P\.B: .*overlaps"):
        peripheral_layout(p, 8)
