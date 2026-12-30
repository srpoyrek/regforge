"""Only an origin-aligned register block supports a size assertion."""

from regforge.ir import AddressBlock, Peripheral, Register
from regforge.layout import asserted_struct_size


def test_asserted_size_includes_trailing_windows_and_real_registers():
    p = Peripheral("P", 0x100, registers=[Register("R", 2, size=32)])
    assert asserted_struct_size(p, 16) is None
    p.address_blocks = [AddressBlock(0, 2)]
    assert asserted_struct_size(p, 16) == 8
    p.address_blocks.append(AddressBlock(6, 2, "buffer"))
    assert asserted_struct_size(p, 16) == 16
