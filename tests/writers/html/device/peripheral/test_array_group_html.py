"""Compact array summaries on the device, peripheral and register pages."""

from regforge.ir import Cluster, Device, Dim, EnumeratedValue, Field, Peripheral, Register
from regforge.resolution import apply_name_affixes, expand_dim, resolve_alternates
from regforge.writers import HtmlWriter
from regforge.writers.html.context import RenderContext
from regforge.writers.html.device.peripheral.array_group import ArrayGroupHtml


def _rows(elements):
    return ArrayGroupHtml(RenderContext.default()).rows(elements)


def test_no_rows_for_a_lone_element_or_a_template_before_expansion():
    assert _rows([Register("R", 0)]) == []
    assert _rows([Field("F%s", 0, 1, dim=Dim(2, 1))]) == []


def test_kept_arrays_have_a_range_type_and_escaped_index_names_and_descriptions():
    dim = Dim(
        2,
        16,
        array=True,
        name="Ch<T>",
        header_enum_name="ChannelIndex",
        array_index=[EnumeratedValue("R&X", 0, "<receive>"), EnumeratedValue("TX", 1)],
    )
    (row,) = _rows([Cluster("CH", 0, dim=dim)])
    assert "CH[0…1]" in row and "0x10 units" in row
    assert "Ch&lt;T&gt;" in row and "ChannelIndex" in row
    assert "[0] R&amp;X — &lt;receive&gt;" in row and "[1] TX" in row
    assert "<receive>" not in row


def test_kept_single_element_arrives_once_and_fields_use_bits():
    (row,) = _rows([Field("F", 0, 2, dim=Dim(1, 2, array=True))])
    assert "F[0]" in row and "2 bits" in row and "…" not in row


def test_peripheral_and_nested_register_links_use_the_resolved_names():
    fields = [Field("MODE%s", 0, 1, dim=Dim(2, 2))]
    registers = [Register("R%s", 0, size=8, dim=Dim(2, 4), fields=fields)]
    group = Cluster("CH%s", 0, dim=Dim(2, 16), clusters=[Cluster("SUB", 0, registers=registers)])
    p = Peripheral("P%s", 0, dim=Dim(2, 0x100, ["A", "B"]), clusters=[group], prepend_to_name="X_")
    device = Device("Chip", peripherals=[p])
    assert not expand_dim(device)
    apply_name_affixes(device)
    html = HtmlWriter().render(device)
    assert 'href="#PA">PA</a>,' in html and "label B" in html
    assert "CH0.SUB.R%s" in html and "CH1.SUB.R%s" in html
    assert 'href="#PA.CH0.SUB.X_R0">CH0.SUB.X_R0</a>,' in html
    assert 'id="PA.CH0.SUB.X_R0"' in html
    assert "<b>MODE%s</b>" in html and "MODE1" in html and "2 bits" in html


def test_alternate_groups_use_their_resolved_register_names():
    p = Peripheral(
        "P",
        0,
        registers=[
            Register("R%s", 0, dim=Dim(2, 4)),
            Register("R%s", 0, dim=Dim(2, 4), alternate_group="Cal"),
        ],
    )
    device = Device("Chip", peripherals=[p])
    assert not expand_dim(device) and not resolve_alternates(device)
    plain, cal = ArrayGroupHtml(RenderContext.default()).rows(p.registers, "P")
    assert 'href="#P.R0"' in plain and "R0_Cal" not in plain
    assert 'href="#P.R0_Cal"' in cal and "(Cal)" in cal and 'href="#P.R1_Cal"' in cal
