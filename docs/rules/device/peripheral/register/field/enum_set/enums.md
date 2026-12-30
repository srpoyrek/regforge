---
code:
  - regforge/writers/c/naming.py
  - regforge/resolution/device/peripheral/register/field/enum_set/enumerated_value.py
  - regforge/resolution/device/peripheral/register/field/enum_set/enum_usage.py
  - regforge/resolution/device/peripheral/register/field/enum_set/enum_set.py
  - regforge/resolution/placeholder.py
  - regforge/resolution/device/peripheral/register/field/field.py
  - regforge/ir/device/peripheral/register/field/enum_set/enumerated_value.py
  - regforge/ir/device/peripheral/register/field/enum_set/enum_set.py
tests:
  - tests/writers/c/test_enum_constants.py
  - tests/resolution/device/peripheral/register/field/enum_set/test_enumerated_value_resolution.py
  - tests/resolution/device/peripheral/register/field/enum_set/test_enum_usage_resolution.py
  - tests/resolution/device/peripheral/register/field/enum_set/test_enum_set_resolution.py
  - tests/resolution/test_placeholder.py
  - tests/resolution/device/peripheral/register/field/test_field_resolution.py
---

# Enumerated values

An enumerated set gives names to field values. A field can have separate
sets for reads and writes. For example, reading `1` may mean `BUSY` while
writing `1` requests `START`.

| Form | Example | Matches |
|---|---|---|
| Number | `2` | Only `2` |
| Pattern | `0b01xx` | `4` through `7` |
| Default | `isDefault=true` | Values without an explicit match |

## Read and write sets

A set with the requested direction takes priority over a `read-write` set.
HTML displays the direction when a field has multiple sets. The C header
emits constants for explicit numbers. Patterns and defaults have no single
constant.

When `ON` means `0` on read and `1` on write, C uses `MODE_READ_ON` and
`MODE_WRITE_ON` after the register prefix. Identical values with the same
name share one constant. If the same set uses `FAST` for both `1` and `2`,
the constants end in `FAST_VALUE_1` and `FAST_VALUE_2`. An explicit name
that conflicts with a generated one stops C generation.

## Diagnostics

| Condition | Result |
|---|---|
| A number or pattern exceeds the field width | Error |
| Two entries cover the same number | Warning, including a pattern and an explicit value |
| Repeated name | Warning, except for reserved placeholders |
| More than one default in a set | Warning |
| Two sets cover the same direction | Warning |
| An enumeration describes an operation the field forbids | Warning |

Collision checks skip patterns with more than 16 wildcard bits.
A catch-all cannot by itself satisfy [`useEnumeratedValues`](../../side-effects.md#write-constraints).

[CMSIS-SVD](../../../../../formats/svd.md#field) · [HTML reference](../../../../../targets/html.md) · [C header](../../../../../targets/c.md#field-macros)
