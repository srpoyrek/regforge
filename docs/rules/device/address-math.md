---
code:
  - regforge/geometry/units.py
  - regforge/validation/device/device.py
  - regforge/geometry/device/peripheral/peripheral.py
  - regforge/geometry/device/peripheral/register/register.py
tests:
  - tests/layout/test_block.py
  - tests/validation/device/test_device.py
  - tests/readers/svd/whole_file/test_address_units.py
  - tests/geometry/test_units.py
---

# Addresses and offsets

Add the peripheral base, each enclosing cluster offset and the register
offset. All terms use the device's address units.

## Example

| Component of `DMA.CH.CTRL` | Address units |
|---|---|
| `DMA` base | `0x4000` |
| `CH` offset | `0x20` |
| `CTRL` offset within `CH` | `0x04` |
| Register address | **`0x4024`** |

For an array, add `index × dimIncrement` at each indexed level. With a channel
stride of `0x10`, `CH[2].CTRL` is at `0x4044`.

## Address units and bytes

`addressUnitBits` is the number of bits in one address step. The default is
8. With 16-bit address units, an offset of 4 represents 8 bytes.
The C writer requires 8-bit address units and exits with code 4 for other widths.

A 32-bit register occupies four 8-bit units. Four such registers with a stride
of eight units occupy 28 units from the first start through the final byte.
The three gaps account for 12 of those units.

## Diagnostics

| Condition | Result |
|---|---|
| Bus narrower than an address unit or not a multiple of it | Error |
| Address unit width is not a power of two | Warning |
| Register wider than the bus, misaligned or a fractional number of address units | Warning |
| Repeated elements overlap or a field extends past its register | Error |
| Register array stride exceeds the element size | Warning with the gap size |
| Peripheral extends beyond the 32-bit address space | Error |

See [address blocks](peripheral/address-blocks.md) for boundaries and padding.

[CMSIS-SVD](../formats/svd.md#device) · [HTML reference](../targets/html.md) · [C header](../targets/c.md#layout-constants)
