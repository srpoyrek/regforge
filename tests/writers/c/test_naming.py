"""C and HTML share resolved hardware names."""

from regforge.ir import Device, Peripheral, Register
from regforge.naming import Identifier
from regforge.resolution import resolve_alternates
from regforge.writers.c import CConvention, CWriter
from regforge.writers.c.naming import CNaming
from regforge.writers.html import HtmlWriter


def test_a_single_view_name_survives_repeated_rendering_in_either_order():
    registers = [
        Register("DR", 0, size=32),
        Register("DR", 0, size=32, alternate_group="Cal"),
        Register("DR_Cal", 4, size=32),
        Register("DR_CAL_2", 8, size=32),
    ]
    device = Device("Chip", peripherals=[Peripheral("P", 0, registers=registers)])
    assert not resolve_alternates(device)
    before = CWriter().render(device)
    html = HtmlWriter().render(device)
    assert registers[1].name == "DR_Cal_3"
    assert 'id="P.DR_Cal_3"' in html
    assert "P_DR_CAL_3" in before and "->DR.DR_Cal_3" in before
    assert CWriter().render(device) == before


def test_preserve_prefix_and_distinguish_macro_paths_from_labels():
    names = CNaming(Device("Chip", header_prefix="Dc_"), CConvention())
    path = Identifier(("Ch", "Ctrl"))
    assert names.accessor(names.instance("Dma"), path) == "Dc_DMA_CH_CTRL"
    assert str(path) == "Ch.Ctrl"
    assert names.typedef("Dma") == "dc_dma_t"
    assert names.irq("Tim", vector=True) == "Dc_Tim_IRQn"
    used = []
    assert names.index("Ch", used) == "ch_index"
    assert names.index("CH", used) == "ch2_index"


def test_view_and_cluster_have_distinct_names_in_both_writers():
    from regforge.ir import Cluster

    registers = [Register("DR", 0, size=32), Register("DR", 0, size=32, alternate_group="Cal")]
    cluster = Cluster("DR_Cal", 4, registers=[Register("VAL", 0, size=32)])
    port = Peripheral("ADC", 0, registers=registers, clusters=[cluster])
    device = Device("Chip", peripherals=[port])
    assert not resolve_alternates(device)
    header = CWriter().render(device)
    html = HtmlWriter().render(device)
    assert "#define ADC_DR_CAL_2 (ADC->DR.DR_Cal_2)" in header
    assert "#define ADC_DR_CAL_VAL (ADC->DR_Cal.VAL)" in header
    assert 'id="ADC.DR_Cal_2"' in html
    assert 'id="ADC.DR_Cal.VAL"' in html
