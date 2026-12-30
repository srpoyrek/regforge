---
code:
  - regforge/layout/footprint.py
  - regforge/validation/device/peripheral/address_block.py
  - regforge/geometry/device/peripheral/peripheral.py
tests:
  - tests/layout/test_block.py
  - tests/validation/device/peripheral/test_address_block.py
  - tests/validation/device/peripheral/test_unowned_gaps.py
  - tests/geometry/device/peripheral/test_peripheral.py
---

# Address blocks

An `addressBlock` reserves an interval relative to a peripheral base.
Its `offset` is the start and its `size` is the number of address units.

| Usage | C layout |
|---|---|
| `registers` | Register and cluster members |
| `buffer` | A volatile array of bus-width elements, or bytes if the window does not divide evenly |
| `reserved` | Padding with no register accessor |

## Boundaries

A peripheral at `0x4000` with a block at offset `0x20` and size `0x10`
covers `0x4020` through `0x402F`. The next block may begin at `0x4030`.

Checks report overlapping blocks, registers outside the declared space
and overlapping peripherals. Padding outside all declared blocks produces
a warning. Without a block, the register layout determines the extent.

## Inheritance and C layout

A peripheral that inherits its layout also inherits the base's blocks unless
it declares its own. A single register block starting at offset zero can
supply the C struct size. The header checks that size at compile time.

[Example SVD](../../formats/svd.md#a-registers-block-and-a-buffer-block) · [Generated C](../../targets/c.md#a-registers-block-and-a-buffer-block)

[CMSIS-SVD](../../formats/svd.md#peripheral) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md#struct-size)
