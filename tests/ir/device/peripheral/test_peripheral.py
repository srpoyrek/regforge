"""Peripheral: a block mapped at a base address, with what it holds."""

from regforge.ir import AddressBlock, Cluster, Interrupt, Peripheral, Register


def test_a_peripheral_with_a_name_and_a_base_holds_nothing_yet():
    peripheral = Peripheral("UART0", 0x4000C000)
    assert (peripheral.name, peripheral.base_address) == ("UART0", 0x4000C000)
    assert peripheral.alternate_sets == [] and peripheral.registers == []
    assert peripheral.interrupts == [] and peripheral.address_blocks == []
    assert peripheral.clusters == []


def test_it_keeps_the_affixes_its_register_names_take():
    peripheral = Peripheral("UART0", 0x0, prepend_to_name="UART_", append_to_name="_REG")
    assert (peripheral.prepend_to_name, peripheral.append_to_name) == ("UART_", "_REG")


def test_affixing_wraps_every_register_name_it_holds():
    peripheral = Peripheral(
        "U", 0x0, prepend_to_name="A_", append_to_name="_B", registers=[Register("CR", 0x0)]
    )
    peripheral.affix_register_names()
    assert [r.name for r in peripheral.registers] == ["A_CR_B"]


def test_affixing_reaches_the_registers_inside_its_clusters():
    inner = Cluster("SUB", 0x0, registers=[Register("R", 0x0)])
    peripheral = Peripheral(
        "U",
        0x0,
        prepend_to_name="U_",
        clusters=[Cluster("CH", 0x0, registers=[Register("CTRL", 0x0)], clusters=[inner])],
    )
    peripheral.affix_register_names()
    cluster = peripheral.clusters[0]
    assert [r.name for r in cluster.registers] == ["U_CTRL"]
    assert [r.name for r in cluster.clusters[0].registers] == ["U_R"]


def test_affixing_leaves_its_own_name_and_its_cluster_names_be():
    peripheral = Peripheral("U", 0x0, prepend_to_name="U_", clusters=[Cluster("CH", 0x0)])
    peripheral.affix_register_names()
    assert peripheral.name == "U" and peripheral.clusters[0].name == "CH"


def test_affixing_a_peripheral_with_no_affix_changes_nothing():
    peripheral = Peripheral("U", 0x0, registers=[Register("CR", 0x0)])
    peripheral.affix_register_names()
    assert [r.name for r in peripheral.registers] == ["CR"]


def test_what_it_inherits_and_how_it_was_made_are_absent_until_stated():
    peripheral = Peripheral("P", 0x0)
    for name in (
        "description",
        "derived_from",
        "group_name",
        "header_struct_name",
        "prepend_to_name",
        "append_to_name",
        "default_size",
        "default_access",
        "default_reset_value",
        "default_reset_mask",
        "default_protection",
        "dim",
        "expanded_from",
        "origin",
    ):
        assert getattr(peripheral, name) is None, name


def test_each_peripheral_has_lists_of_its_own():
    one, other = Peripheral("A", 0x0), Peripheral("B", 0x0)
    one.clusters.append(Cluster("C", 0x0))
    one.interrupts.append(Interrupt("I", 1))
    one.address_blocks.append(AddressBlock(0x0, 0x4))
    assert other.clusters == [] and other.interrupts == [] and other.address_blocks == []
