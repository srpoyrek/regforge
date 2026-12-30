"""C writer: register base type keyed on size; guard on unmappable sizes."""

import pytest

from regforge.ir import Cluster, Device, Dim, Field, Peripheral, Register
from regforge.validation import run_checks
from regforge.writers.base import EmitError
from regforge.writers.c import CWriter
from regforge.writers.html import HtmlWriter


def _render_with_register(size):
    device = Device(
        name="Chip",
        peripherals=[
            Peripheral(
                name="P",
                base_address=0,
                registers=[Register(name="R", address_offset=0, size=size)],
            )
        ],
    )
    return CWriter().render(device)


def test_type_selected_from_size():
    assert "volatile uint8_t R;" in " ".join(_render_with_register(8).split())
    assert "volatile uint16_t R;" in " ".join(_render_with_register(16).split())
    assert "volatile uint32_t R;" in " ".join(_render_with_register(32).split())
    assert "volatile uint64_t R;" in " ".join(_render_with_register(64).split())


def test_bus_width_macro_emitted():
    output = CWriter().render(Device(name="Chip", bus_width=32))
    assert "#define CHIP_BUS_WIDTH (32U)" in output


def test_unmappable_size_is_refused():
    with pytest.raises(EmitError) as exc:
        _render_with_register(24)
    assert "24" in str(exc.value)
    assert "no C type mapping" in str(exc.value)


def test_nested_field_path_is_consistent_across_checks_html_and_c():
    register = Register("CTRL", 4, size=8, fields=[Field("EN", 8, 1)])
    ch = Cluster("CH", 0x10, registers=[register])
    device = Device("Chip", peripherals=[Peripheral("DMA", 0x100, clusters=[ch])])
    assert any("DMA.CH.CTRL.EN" in str(finding) for finding in run_checks(device))
    assert 'id="DMA.CH.CTRL"' in HtmlWriter().render(device)
    with pytest.raises(EmitError, match=r"DMA\.CH\.CTRL\.EN: bits 8\.\.8"):
        CWriter().render(device)


def test_array_and_unexpanded_fields_use_all_cluster_names():
    field = Field("EN", 0, 1, dim=Dim(3, 4, array=True))
    register = Register("CTRL", 0, size=8, fields=[field])
    ch = Cluster("CH", 0, clusters=[Cluster("SUB", 0, registers=[register])])
    device = Device("Chip", peripherals=[Peripheral("DMA", 0, clusters=[ch])])
    with pytest.raises(EmitError, match=r"DMA\.CH\.SUB\.CTRL\.EN: bits 0\.\.8"):
        CWriter().render(device)
    field.name = "EN%s"
    with pytest.raises(EmitError, match=r"DMA\.CH\.SUB\.CTRL\.EN%s"):
        CWriter().render(device)
