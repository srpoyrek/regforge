---
code:
  - regforge/resolution/device/peripheral/register/field/field.py
  - regforge/resolution/placeholder.py
  - regforge/ir/device/peripheral/register/field/field.py
  - regforge/resolution/collector.py
  - regforge/check.py
tests:
  - tests/resolution/device/peripheral/register/field/test_field_resolution.py
  - tests/resolution/test_placeholder.py
  - tests/resolution/test_collector.py
  - tests/ir/device/peripheral/register/field/test_field.py
---

# Fields

A field names one or more adjacent bits in a register. Its first bit is
`bitOffset`. Its last bit is `bitOffset + bitWidth − 1`.

| SVD notation | Example for bits 5–4 |
|---|---|
| Offset and width | `bitOffset=4`, `bitWidth=2` |
| Low and high bit | `lsb=4`, `msb=5` |
| Bit range | `[5:4]` |

A two-bit `MODE` field at offset 4 has mask `0x30`. With register value
`0x20`, the field value is `2`. [Enumerated values](enum_set/enums.md)
can give it a name.

## Validation

| Condition | Result |
|---|---|
| A field extends past the register width | Error. C generation stops. |
| Two fields claim the same bits | Warning naming the fields and shared bits |
| Two fields have the same name | Warning, except for reserved placeholders |
| A field array extends past the register | Error identifying the affected copies |

An [array](../../arrays.md) of fields uses a step in bits.
[Access and write constraints](../side-effects.md) apply to each field.

[CMSIS-SVD](../../../../formats/svd.md#field) · [HTML reference](../../../../targets/html.md) · [C header](../../../../targets/c.md#field-macros)
