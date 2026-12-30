---
code:
  - regforge/validation/collision.py
  - regforge/ir/device/peripheral/register/bit.py
  - regforge/validation/device/peripheral/register/bit.py
  - regforge/validation/collector.py
  - regforge/validation/checks.py
tests:
  - tests/ir/device/peripheral/register/test_bit.py
  - tests/validation/device/peripheral/register/test_bit.py
  - tests/validation/test_collision.py
  - tests/validation/test_collector.py
---

# Register bits

Bit 0 is the least significant bit. A register of width 8 has positions
0 through 7. Each position has a reset state and may belong to a field.

| Field | Offset | Width | Bits | Mask |
|---|---|---|---|---|
| `ENABLE` | 0 | 1 | 0 | `0x01` |
| `MODE` | 1 | 2 | 2–1 | `0x06` |

Bits 3–7 have no declared field. A bit outside `resetMask` has an unknown
reset value, even if `resetValue` contains a value at that position.

## Overlaps

If a second field starts at bit 2, it overlaps `MODE`. Validation reports
the shared bit and both field names. The HTML bit map displays the first
declared field at that position. Both fields remain in the field table.

A field reaching bit 8 in an 8-bit register produces an error.
See [field ranges](field/fields.md) for the calculation.

[CMSIS-SVD](../../../formats/svd.md#field) · [HTML reference](../../../targets/html.md) · [C header](../../../targets/c.md#field-macros)
