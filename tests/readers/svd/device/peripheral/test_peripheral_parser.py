"""PeripheralParser: reads a <peripheral> element."""

import xml.etree.ElementTree as ET

from regforge.ir import (
    Access,
    Protection,
)
from regforge.readers.svd.device.peripheral.peripheral import PeripheralParser
from regforge.readers.svd.element_parser import ParseContext


def _el(xml: str) -> ET.Element:
    return ET.fromstring(xml)


def test_a_peripheral_reads_its_children_from_the_right_places():
    peripheral = PeripheralParser(ParseContext()).parse(
        _el(
            "<peripheral derivedFrom='UART0'><name>UART1</name>"
            "<baseAddress>0x40005000</baseAddress><groupName>UART</groupName>"
            "<size>32</size><access>read-write</access><protection>s</protection>"
            "<addressBlock><offset>0</offset><size>0x20</size><usage>registers</usage>"
            "</addressBlock><interrupt><name>U1</name><value>21</value></interrupt>"
            "<registers><register><name>DR</name><addressOffset>0x4</addressOffset></register>"
            "<cluster><name>CH</name><addressOffset>0x10</addressOffset></cluster>"
            "</registers></peripheral>"
        )
    )
    assert (peripheral.name, peripheral.base_address) == ("UART1", 0x40005000)
    assert (peripheral.derived_from, peripheral.group_name) == ("UART0", "UART")
    assert peripheral.default_size == 32 and peripheral.default_access is Access.READ_WRITE
    assert peripheral.default_protection is Protection.SECURE
    assert [b.size for b in peripheral.address_blocks] == [0x20]
    assert [i.value for i in peripheral.interrupts] == [21]
    assert [r.name for r in peripheral.registers] == ["DR"]
    assert [c.name for c in peripheral.clusters] == ["CH"]


def test_it_reads_the_affixes_its_register_names_take():
    peripheral = PeripheralParser(ParseContext()).parse(
        _el(
            "<peripheral><name>UART0</name><baseAddress>0x0</baseAddress>"
            "<prependToName>UART_</prependToName><appendToName>_REG</appendToName>"
            "</peripheral>"
        )
    )
    assert (peripheral.prepend_to_name, peripheral.append_to_name) == ("UART_", "_REG")


def test_a_peripheral_that_states_no_affix_has_none():
    peripheral = PeripheralParser(ParseContext()).parse(
        _el("<peripheral><name>P</name><baseAddress>0x0</baseAddress></peripheral>")
    )
    assert peripheral.prepend_to_name is None and peripheral.append_to_name is None


def test_a_blank_affix_is_no_affix():
    peripheral = PeripheralParser(ParseContext()).parse(
        _el(
            "<peripheral><name>P</name><baseAddress>0x0</baseAddress>"
            "<prependToName>  </prependToName><appendToName></appendToName></peripheral>"
        )
    )
    assert peripheral.prepend_to_name is None and peripheral.append_to_name is None
