"""Register validation owns the field checks in its hardware scope."""

from regforge.ir import Field, Register
from regforge.resolution import RegisterResolution


def test_unresolved_width_defers_field_bounds():
    register = Register("CTRL", 0, fields=[Field("EN", 8, 1)])
    rule = RegisterResolution(register, "DMA.CH.CTRL")
    assert not rule.findings()
    register.size = 8
    assert "DMA.CH.CTRL.EN: bits 8..8" in str(rule)


def test_three_overlapping_fields_are_compared_once_per_pair():
    register = Register("R", 0, size=8, fields=[Field(name, 0, 1) for name in "ABC"])
    assert len(RegisterResolution(register, "P.R").findings()) == 3
