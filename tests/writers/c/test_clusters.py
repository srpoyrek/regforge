"""C writer: clusters as nested struct types, single or as arrays."""

import re

import pytest

from regforge.ir import Access, Cluster, Device, Dim, Field, Peripheral, Register
from regforge.resolution import expand_dim, resolve_defaults, resolve_derived
from regforge.writers.base import EmitError
from regforge.writers.c import CWriter


def _squash(text: str) -> str:
    return re.sub(r" +", " ", text)


def _render(*peripherals: Peripheral) -> str:
    device = Device(name="Chip", header_prefix="DC_", peripherals=list(peripherals))
    expand_dim(device)
    resolve_derived(device)
    resolve_defaults(device)
    return CWriter().render(device)


def _dma(*clusters: Cluster) -> Peripheral:
    return Peripheral(
        "DMA",
        0x40020000,
        description="Direct memory access",
        registers=[Register("CFG", 0x0, size=32)],
        clusters=list(clusters),
    )


def test_cluster_becomes_a_nested_type_and_member():
    cluster = Cluster(
        "STAT",
        0x10,
        description="Status block",
        registers=[
            Register("FLAGS", 0x0, size=32),
            Register("ERR", 0x4, size=32, access=Access.READ_ONLY),
        ],
    )
    output = _render(_dma(cluster))
    squashed = _squash(output)
    assert output.index("} dc_dma_stat_t;") < output.index("} dc_dma_t;")  # defined before use
    assert "/* DMA.STAT -- Status block */" in output
    assert "volatile const uint32_t ERR;" in squashed
    assert (
        "REGFORGE_STATIC_ASSERT(offsetof(dc_dma_stat_t, ERR) == DC_DMA_STAT_ERR_OFFSET, "
        'DC_DMA_STAT_ERR_OFFSET_CHECK, "DMA.STAT.ERR offset");' in output
    )
    assert "dc_dma_stat_t STAT;" in squashed
    assert (
        "REGFORGE_STATIC_ASSERT(offsetof(dc_dma_t, STAT) == DC_DMA_STAT_OFFSET, "
        'DC_DMA_STAT_OFFSET_CHECK, "DMA.STAT offset");' in output
    )
    assert "#define DC_DMA_STAT_SIZE (0x00000008UL)" in squashed  # its extent: FLAGS + ERR
    assert (  # a single cluster is checked on its own terms, not via the parent's padding
        "REGFORGE_STATIC_ASSERT(sizeof(dc_dma_stat_t) == DC_DMA_STAT_SIZE, "
        'DC_DMA_STAT_SIZE_CHECK, "DMA.STAT size vs its last register");' in output
    )
    assert "/* DMA.STAT.ERR */" in output
    assert "#define DC_DMA_STAT_ERR (DC_DMA->STAT.ERR)" in output  # the path, not an address


def test_array_cluster_is_padded_asserted_and_indexed():
    cluster = Cluster(
        "CH[%s]",
        0x10,
        dim=Dim(4, 0x10),
        description="DMA channel",
        registers=[
            Register("CTRL", 0x0, size=32, fields=[Field("EN", 0, 1)]),
            Register("SRC", 0x4, size=32),
        ],
    )
    output = _render(_dma(cluster))
    squashed = _squash(output)
    assert "/* DMA.CH -- DMA channel (4 elements, 0x10 bytes apart) */" in output
    assert "uint8_t RESERVED0[DC_DMA_CH_RESERVED0_SIZE];" in squashed  # padded to the stride
    assert "#define DC_DMA_CH_RESERVED0_SIZE (0x00000008UL)" in squashed  # named in the type
    assert (
        "REGFORGE_STATIC_ASSERT(sizeof(dc_dma_ch_t) == DC_DMA_CH_STRIDE, "
        'DC_DMA_CH_STRIDE_CHECK, "DMA.CH element size vs dimIncrement");' in output
    )
    assert "dc_dma_ch_t CH[DC_DMA_CH_COUNT];" in squashed
    # The element size is asserted on the type above, so the member needs nothing
    # more than its offset: the count is the bound and a C array has no padding.
    assert "DC_DMA_CH_ARRAY_CHECK" not in output
    assert "DC_DMA_CH_LAST_CHECK" not in output
    assert "/* DMA.CH[4].CTRL */" in output
    assert "#define DC_DMA_CH_CTRL(ch_index) (DC_DMA->CH[(ch_index)].CTRL)" in output
    assert "#define DC_DMA_CH_SRC(ch_index) (DC_DMA->CH[(ch_index)].SRC)" in output
    assert "#define DC_DMA_CH_CTRL_EN_Pos (0U)" in output  # fields are index-free


def test_array_register_inside_array_cluster_takes_two_indices():
    cluster = Cluster(
        "CH[%s]",
        0x10,
        dim=Dim(2, 0x20),
        registers=[Register("BUF[%s]", 0x0, size=32, dim=Dim(4, 4))],
    )
    output = _render(_dma(cluster))
    assert "#define DC_DMA_CH_BUF_COUNT (4U)" in _squash(output)
    assert (  # one parameter per array on the path, outermost first, each named for its array
        "#define DC_DMA_CH_BUF(ch_index, buf_index) "
        "(DC_DMA->CH[(ch_index)].BUF[(buf_index)])" in output
    )
    assert (  # the inner array is asserted inside its own type: offset and element
        "REGFORGE_STATIC_ASSERT(offsetof(dc_dma_ch_t, BUF) == DC_DMA_CH_BUF_OFFSET, "
        'DC_DMA_CH_BUF_OFFSET_CHECK, "DMA.CH.BUF offset");' in output
    )
    assert (
        "REGFORGE_STATIC_ASSERT(sizeof(((dc_dma_ch_t *)0)->BUF[0]) == DC_DMA_CH_BUF_STRIDE, "
        'DC_DMA_CH_BUF_STRIDE_CHECK, "DMA.CH.BUF element size vs dimIncrement");' in output
    )


def test_copies_of_a_cluster_share_one_type():
    cluster = Cluster("CH%s", 0x10, dim=Dim(3, 0x10), registers=[Register("CTRL", 0x0, size=32)])
    output = _render(_dma(cluster))
    squashed = _squash(output)
    assert output.count("} dc_dma_ch_t;") == 1
    assert all(f"dc_dma_ch_t CH{index};" in squashed for index in range(3))
    assert "#define DC_DMA_CH1_CTRL (DC_DMA->CH1.CTRL)" in output


def test_nested_cluster_types_are_defined_innermost_first():
    inner = Cluster("SUB", 0x8, registers=[Register("R", 0x0, size=32)])
    cluster = Cluster("CH", 0x10, registers=[Register("CTRL", 0x0, size=32)], clusters=[inner])
    output = _render(_dma(cluster))
    assert (
        output.index("} dc_dma_ch_sub_t;")
        < output.index("} dc_dma_ch_t;")
        < output.index("} dc_dma_t;")
    )
    assert "dc_dma_ch_sub_t SUB;" in _squash(output)
    assert "#define DC_DMA_CH_SUB_R (DC_DMA->CH.SUB.R)" in output


def test_header_struct_name_names_the_cluster_type():
    cluster = Cluster(
        "CH", 0x10, header_struct_name="CHANNEL", registers=[Register("CTRL", 0x0, size=32)]
    )
    output = _render(_dma(cluster))
    assert "} dc_dma_channel_t;" in output
    assert "dc_dma_channel_t CH;" in _squash(output)  # the member keeps the cluster's name


def test_same_type_name_wanted_twice_falls_back_to_the_cluster_name():
    first = Cluster("A", 0x10, header_struct_name="CH", registers=[Register("R", 0x0, size=32)])
    second = Cluster(
        "B",
        0x20,
        header_struct_name="CH",
        registers=[Register("R", 0x0, size=32), Register("S", 0x4, size=32)],
    )
    output = _render(_dma(first, second))
    assert "} dc_dma_ch_t;" in output and "} dc_dma_b_t;" in output


def test_family_instances_share_the_cluster_types():
    def channels() -> Cluster:
        return Cluster("CH[%s]", 0x10, dim=Dim(2, 0x10), registers=[Register("CTRL", 0x0, size=32)])

    output = _render(
        Peripheral("DMA0", 0x0, group_name="DMA", clusters=[channels()]),
        Peripheral("DMA1", 0x1000, group_name="DMA", clusters=[channels()]),
    )
    assert output.count("} dc_dma_ch_t;") == 1  # one nested type for the whole family
    assert "#define DC_DMA0_CH_CTRL(ch_index)" in output
    assert "#define DC_DMA1_CH_CTRL(ch_index)" in output


def test_empty_cluster_is_refused():
    with pytest.raises(EmitError, match="no registers"):
        _render(_dma(Cluster("CH", 0x10)))


def test_index_names_repeat_with_a_suffix_when_arrays_share_a_name():
    cluster = Cluster(
        "CH[%s]",
        0x10,
        dim=Dim(2, 0x20),
        registers=[Register("CH[%s]", 0x0, size=32, dim=Dim(4, 4))],
    )
    output = _render(_dma(cluster))
    assert (
        "#define DC_DMA_CH_CH(ch_index, ch2_index) (DC_DMA->CH[(ch_index)].CH[(ch2_index)])"
        in output
    )


def test_unpacked_register_inside_a_cluster_array_falls_back_to_the_address():
    cluster = Cluster(
        "CH[%s]",
        0x10,
        dim=Dim(2, 0x20),
        registers=[Register("D[%s]", 0x0, size=32, dim=Dim(2, 8))],  # stride 8 > 4: holes
    )
    output = _render(_dma(cluster))
    squashed = _squash(output)
    assert "volatile uint32_t D0;" in squashed and "volatile uint32_t D1;" in squashed
    assert (  # no D[] member to index, so the macro is the address sum, both indices named
        "#define DC_DMA_CH_D(ch_index, d_index) (*(volatile uint32_t *)(DC_DMA_BASE + "
        "DC_DMA_CH_OFFSET + (ch_index) * DC_DMA_CH_STRIDE + DC_DMA_CH_D_OFFSET + "
        "(d_index) * DC_DMA_CH_D_STRIDE))" in output
    )


def test_single_cluster_ending_mid_word_is_sized_to_its_alignment():
    # CTRL is 4 bytes, FLAG one byte at 0x4: the extent is 5 but the C type is 8.
    cluster = Cluster(
        "STAT",
        0x10,
        registers=[Register("CTRL", 0x0, size=32), Register("FLAG", 0x4, size=8)],
    )
    output = _render(_dma(cluster))
    assert "#define DC_DMA_STAT_SIZE (0x00000008UL)" in _squash(output)


def test_distinct_nested_type_requests_survive_outer_family_grouping():
    def dma(name, base, requested):
        sub = Cluster("SUB", 0, header_struct_name=requested, registers=[Register("R", 0, size=32)])
        return Peripheral(name, base, group_name="DMA", clusters=[Cluster("CH", 0, clusters=[sub])])

    output = _render(dma("DMA0", 0, "Port"), dma("DMA1", 0x100, "Channel"))
    assert "} dc_dma_ch_port_t;" in output
    assert "} dc_dma1_ch_channel_t;" in output
    assert "by type name" in output and "cluster type name" in output


def test_same_parent_type_with_different_nested_requests_is_not_reused():
    def block(name, offset, requested):
        sub = Cluster("SUB", 0, header_struct_name=requested, registers=[Register("R", 0, size=32)])
        return Cluster(name, offset, header_struct_name="Port", clusters=[sub])

    output = _render(_dma(block("A", 4, "Left"), block("B", 8, "Right")))
    assert "} dc_dma_port_left_t;" in output and "} dc_dma_b_right_t;" in output


def test_instance_alias_has_priority_over_a_cluster_type():
    channel = Cluster("CH", 4, registers=[Register("R", 0, size=32)])
    other = Peripheral("DMA_CH", 0x100, group_name="OTHER", registers=[Register("S", 0, size=32)])
    output = _render(_dma(channel), other)
    assert "typedef dc_other_t dc_dma_ch_t;" in output
    assert "} dc_dma_ch_2_t;" in output


def test_register_and_cluster_paths_cannot_claim_the_same_macro():
    p = Peripheral(
        "P",
        0,
        registers=[Register("CH_CTRL", 0, size=32)],
        clusters=[Cluster("CH", 4, registers=[Register("CTRL", 0, size=32)])],
    )
    with pytest.raises(EmitError, match=r"P.CH.CTRL: C macro DC_P_CH_CTRL already names P.CH_CTRL"):
        _render(p)


def test_macro_case_folding_cannot_hide_a_second_peripheral():
    a = Peripheral("Port", 0, group_name="G", registers=[Register("R", 0, size=32)])
    b = Peripheral("PORT", 4, group_name="G", registers=[Register("R", 0, size=32)])
    with pytest.raises(EmitError, match="C macro DC_PORT already names Port"):
        _render(a, b)


def test_register_and_cluster_cannot_be_same_named_struct_members():
    cluster = Cluster("CFG", 4, registers=[Register("CTRL", 0, size=32)])
    with pytest.raises(EmitError, match="duplicate C member CFG"):
        _render(_dma(cluster))


def test_generated_padding_cannot_hide_a_declared_member():
    p = Peripheral("P", 0, registers=[Register("RESERVED0", 4, size=32)])
    with pytest.raises(EmitError, match="duplicate C member RESERVED0"):
        _render(p)
