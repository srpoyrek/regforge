"""Final hardware names after expansion, alternate grouping and register affixes."""

from regforge.diagnostics import Severity
from regforge.ir import AlternateSet, Cluster, Device, Dim, Peripheral, Register
from regforge.resolution import apply_name_affixes, expand_dim, resolve_alternates
from regforge.validation import check_names, run_checks


def test_expansion_clashing_with_a_literal_names_both_offsets():
    regs = [Register("R0", 0xD0), Register("R%s", 0x190, dim=Dim(2, 0xC0))]
    device = Device("Chip", peripherals=[Peripheral("DMA", 0, registers=regs)])
    assert not expand_dim(device) and not resolve_alternates(device)
    (finding,) = check_names(device)
    assert finding.severity is Severity.ERROR
    assert finding.message == "DMA.R0: duplicate name at offsets 0xd0 and 0x190"
    assert finding in run_checks(device)


def test_register_names_belong_to_their_own_block():
    sub = Cluster("SUB", 0, registers=[Register("R", 0)])
    ch = Cluster("CH", 4, registers=[Register("R", 4)], clusters=[sub])
    p = Peripheral("P", 0, registers=[Register("R", 0)], clusters=[ch], prepend_to_name="A_")
    device = Device("Chip", peripherals=[p])
    apply_name_affixes(device)
    assert not check_names(device)
    sub.alternate_sets.append(AlternateSet((Register("A_R", 4),)))
    (finding,) = check_names(device)
    assert "P.CH.SUB.A_R" in finding.message


def test_register_and_cluster_share_one_member_namespace():
    p = Peripheral("P", 0, registers=[Register("CH", 0)], clusters=[Cluster("CH", 4)])
    (finding,) = check_names(Device("Chip", peripherals=[p]))
    assert "P.CH: duplicate name" in finding.message


def test_peripherals_report_base_addresses():
    device = Device("Chip", peripherals=[Peripheral("P", 0), Peripheral("P", 0x100)])
    (finding,) = check_names(device)
    assert finding.message == "Chip.P: duplicate name at base addresses 0x0 and 0x100"
