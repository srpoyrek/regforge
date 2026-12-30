"""Array checks are relative to their enclosing scope and the first copy."""

from regforge.ir import ArrayGroup, Cluster, Device, Dim, DimOrigin, Field, Peripheral, Register
from regforge.resolution import expand_dim, resolve_alternates
from regforge.validation import ArrayGroupValidation, collect


def _member(dim, index, offset):
    return Register(f"R{index}", offset, origin=DimOrigin("R%s", dim, index, str(index)))


def test_missing_repeated_and_misplaced_copies_are_separate_findings():
    dim = Dim(3, 4)
    group = ArrayGroup("R%s", dim, (_member(dim, 1, 12), _member(dim, 1, 16)))
    findings = str(ArrayGroupValidation(group, "P"))
    assert "found 2 of 3" in findings and "repeated copy index 1" in findings
    assert "position 0x10" in findings and "at 0xc" in findings


def test_missing_and_incompatible_origins_do_not_crash_comparison():
    dim = Dim(3, 4)
    group = ArrayGroup(
        "R%s", dim, (Register("X", 0), _member(Dim(3, 8), 1, 8), _member(dim, 3, 12))
    )
    findings = ArrayGroupValidation(group, "P").findings()
    assert len(findings) == 3
    assert "outside" in findings[-1].message


def test_nested_members_use_local_offsets_and_their_own_array():
    registers = [
        Register("R%s", 0, size=8, dim=Dim(2, 4), fields=[Field("F%s", 0, 1, dim=Dim(2, 2))])
    ]
    cluster = Cluster("CH%s", 0x10, dim=Dim(2, 16), registers=registers)
    device = Device(
        "Chip", peripherals=[Peripheral("P%s", 0x100, dim=Dim(2, 0x100), clusters=[cluster])]
    )
    assert not expand_dim(device) and not collect(device)
    device.peripherals[1].clusters[1].registers[0].fields[1].bit_offset += 1
    findings = collect(device)
    assert len(findings) == 1 and "P1.CH1.R0.F1" in findings[0].message


def test_same_named_alternates_are_valid_independent_arrays():
    device = Device(
        "Chip",
        peripherals=[
            Peripheral(
                "P",
                0,
                registers=[
                    Register("R%s", 0, dim=Dim(2, 4)),
                    Register("R%s", 0, dim=Dim(2, 4), alternate_group="Cal"),
                ],
            )
        ],
    )
    assert not expand_dim(device) and not resolve_alternates(device)
    assert not collect(device)


def test_corrected_labels_are_not_reported_twice():
    device = Device("Chip", peripherals=[Peripheral("P%s", 0, dim=Dim(2, 4, ["x", "x"]))])
    assert len(expand_dim(device)) == 1
    assert not collect(device)


def test_a_manually_combined_group_cannot_mix_declarations():
    dim = Dim(2, 4)
    second = Register("R1", 4, origin=DimOrigin("R%s", dim, 1, "1", declaration=1))
    group = ArrayGroup("R%s", dim, (_member(dim, 0, 0), second))
    assert "another declaration" in str(ArrayGroupValidation(group, "P"))
