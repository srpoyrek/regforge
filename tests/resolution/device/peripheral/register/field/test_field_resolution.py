"""Field expansion is in bits, regardless of the device address unit."""

from regforge.ir import Device, Dim, Field, Peripheral, Register
from regforge.resolution import expand_dim


def test_field_copies_are_bit_spaced():
    register = Register("R", 0, fields=[Field("EN%s", 1, 1, dim=Dim(2, 3))])
    device = Device(
        "D", address_unit_bits=16, peripherals=[Peripheral("P", 0, registers=[register])]
    )
    assert not expand_dim(device)
    fields = device.peripherals[0].registers[0].fields
    assert [(f.name, f.bit_offset) for f in fields] == [("EN0", 1), ("EN1", 4)]
