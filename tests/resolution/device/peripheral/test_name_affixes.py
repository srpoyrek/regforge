"""prependToName / appendToName: the affixes a peripheral puts on its register names."""

from regforge.ir import AlternateSet, Cluster, Device, Peripheral, Register
from regforge.resolution import apply_name_affixes, resolve_alternates, resolve_derived


def _device(*peripherals: Peripheral) -> Device:
    return Device(name="Chip", peripherals=list(peripherals))


def _names(device: Device, index: int = 0) -> list[str]:
    return [register.name for register in device.peripherals[index].registers]


def test_a_prefix_goes_in_front_of_every_register_name():
    peripheral = Peripheral(
        "UART0", 0x0, prepend_to_name="UART_", registers=[Register("DR", 0x0), Register("SR", 0x4)]
    )
    device = _device(peripheral)
    apply_name_affixes(device)
    assert _names(device) == ["UART_DR", "UART_SR"]


def test_a_suffix_goes_after_every_register_name():
    peripheral = Peripheral("P", 0x0, append_to_name="_REG", registers=[Register("CR", 0x0)])
    device = _device(peripheral)
    apply_name_affixes(device)
    assert _names(device) == ["CR_REG"]


def test_both_affixes_wrap_the_name():
    peripheral = Peripheral(
        "P", 0x0, prepend_to_name="A_", append_to_name="_B", registers=[Register("CR", 0x0)]
    )
    device = _device(peripheral)
    apply_name_affixes(device)
    assert _names(device) == ["A_CR_B"]


def test_a_peripheral_with_no_affix_is_left_alone():
    device = _device(Peripheral("P", 0x0, registers=[Register("CR", 0x0)]))
    apply_name_affixes(device)
    assert _names(device) == ["CR"]


def test_only_the_peripheral_that_declares_one_is_affected():
    device = _device(
        Peripheral("A", 0x0, prepend_to_name="A_", registers=[Register("CR", 0x0)]),
        Peripheral("B", 0x100, registers=[Register("CR", 0x0)]),
    )
    apply_name_affixes(device)
    assert _names(device, 0) == ["A_CR"] and _names(device, 1) == ["CR"]


def test_registers_inside_clusters_take_the_affix_too():
    inner = Cluster("SUB", 0x10, registers=[Register("R", 0x0)])
    outer = Cluster("CH", 0x100, registers=[Register("CTRL", 0x0)], clusters=[inner])
    device = _device(Peripheral("P", 0x0, prepend_to_name="P_", clusters=[outer]))
    apply_name_affixes(device)
    cluster = device.peripherals[0].clusters[0]
    assert [r.name for r in cluster.registers] == ["P_CTRL"]
    assert [r.name for r in cluster.clusters[0].registers] == ["P_R"]


def test_a_cluster_name_is_not_affixed():
    device = _device(
        Peripheral("P", 0x0, prepend_to_name="P_", clusters=[Cluster("CH", 0x0)]),
    )
    apply_name_affixes(device)
    assert device.peripherals[0].clusters[0].name == "CH"


def test_the_peripheral_name_is_not_affixed():
    device = _device(Peripheral("P", 0x0, prepend_to_name="P_", registers=[Register("CR", 0x0)]))
    apply_name_affixes(device)
    assert device.peripherals[0].name == "P"


def test_every_view_of_one_word_takes_the_affix():
    views = AlternateSet((Register("DR", 0x0), Register("RXD", 0x0)))
    device = _device(Peripheral("P", 0x0, prepend_to_name="P_", alternate_sets=[views]))
    apply_name_affixes(device)
    assert _names(device) == ["P_DR", "P_RXD"]


def test_an_alternate_register_is_matched_before_the_affix_is_put_on():
    # The file names the register as declared, so the affix must go on after the merge.
    views = [
        AlternateSet((Register("DR", 0x0, size=32),)),
        AlternateSet((Register("RXD", 0x0, size=32),), joins="DR"),
    ]
    device = _device(Peripheral("P", 0x0, prepend_to_name="P_", alternate_sets=views))
    assert resolve_alternates(device) == []
    apply_name_affixes(device)
    assert [s.names for s in device.peripherals[0].alternate_sets] == [("P_DR", "P_RXD")]


def test_a_derived_peripheral_takes_the_affix_it_inherited():
    base = Peripheral("UART0", 0x0, prepend_to_name="UART_", registers=[Register("DR", 0x0)])
    derived = Peripheral("UART1", 0x100, derived_from="UART0")
    device = _device(base, derived)
    resolve_derived(device)
    apply_name_affixes(device)
    assert _names(device, 1) == ["UART_DR"]


def test_a_derived_layout_inherits_only_the_affixes_it_does_not_override():
    base = Peripheral("U0", 0x0, prepend_to_name="U_", append_to_name="_REG")
    derived = Peripheral(
        "U1", 0x100, derived_from="U0", append_to_name="_ALT", registers=[Register("CR", 0x0)]
    )
    device = _device(derived, base)
    assert resolve_derived(device) == []
    apply_name_affixes(device)
    assert _names(device) == ["U_CR_ALT"]


def test_a_derived_cluster_keeps_its_registers_and_inherits_the_suffix():
    base = Peripheral("U0", 0x0, append_to_name="_REG", registers=[Register("CR", 0x0)])
    cluster = Cluster("CH", 0x0, registers=[Register("DR", 0x0)])
    derived = Peripheral("U1", 0x100, derived_from="U0", clusters=[cluster])
    device = _device(base, derived)
    assert resolve_derived(device) == []
    apply_name_affixes(device)
    assert derived.registers == []
    assert derived.clusters[0].registers[0].name == "DR_REG"


def test_applying_the_affixes_twice_would_double_them_so_the_pass_runs_once():
    device = _device(Peripheral("P", 0x0, prepend_to_name="P_", registers=[Register("CR", 0x0)]))
    apply_name_affixes(device)
    apply_name_affixes(device)
    assert _names(device) == ["P_P_CR"]
