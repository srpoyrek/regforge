"""The writer owns coding style while the hardware names stay shared."""

import pytest

from regforge.ir import Cluster, Device, Dim, Field, Peripheral, Register
from regforge.validation import check_address_math
from regforge.writers.base import EmitError
from regforge.writers.c import CConvention, CWriter
from regforge.writers.html import HtmlWriter


class LowerMacros(CConvention):
    def macro(self, name: str) -> str:
        return name.lower()

    def position(self, field: str) -> str:
        return f"{field}_pos"

    def mask(self, field: str) -> str:
        return f"{field}_mask"

    def typedef(self, stem: str) -> str:
        return f"{stem}_regs"


def test_override_only_the_c_spelling_without_changing_hardware_or_html():
    register = Register("Ctrl", 0, size=32, fields=[Field("Run", 0, 1)])
    cluster = Cluster("Ch", 4, registers=[register])
    port = Peripheral("PortA", 0, group_name="Port", clusters=[cluster])
    device = Device("Chip", header_prefix="DC_", peripherals=[port])
    html = HtmlWriter().render(device)
    default = CWriter().render(device)
    custom = CWriter(convention=LowerMacros()).render(device)
    assert "dc_port_ch_regs" in custom
    assert "typedef dc_port_regs dc_porta_regs;" in custom
    assert "#define DC_porta_ch_ctrl (DC_porta->Ch.Ctrl)" in custom
    assert "DC_porta_ch_ctrl_run_pos" in custom
    assert "DC_porta_ch_ctrl_run_mask" in custom
    assert "DC_port_ch_ctrl_OFFSET" in custom
    assert "DC_port_reserved0_SIZE" in custom
    assert "DC_PORTA_CH_CTRL" in default and "dc_port_ch_t" in default
    assert "PortA.Ch.Ctrl" in html
    assert CWriter().render(device) == default
    assert HtmlWriter().render(device) == html


def test_collision_checks_see_the_custom_macro_name():
    port = Peripheral("Port", 0, registers=[Register("X", 0, size=32), Register("x", 4, size=32)])
    with pytest.raises(EmitError, match="C macro port_x"):
        CWriter(LowerMacros()).render(Device("Chip", peripherals=[port]))


def test_stride_diagnostics_stay_independent_of_the_index_parameter():
    class SlotIndex(CConvention):
        def parameter(self, array: str, number: int = 1) -> str:
            return f"slot{number}"

    array = Register("CH", 0, size=32, dim=Dim(2, 8, array=True))
    device = Device("Chip", peripherals=[Peripheral("ADC", 0, registers=[array])])
    (warning,) = check_address_math(device)
    assert "4 address unit(s) of padding" in warning.message
    assert "ch_index" not in warning.message and "slot1" not in warning.message
    assert "#define ADC_CH(ch_index)" in CWriter().render(device)
    assert "#define ADC_CH(slot1)" in CWriter(SlotIndex()).render(device)
    assert check_address_math(device) == [warning]
