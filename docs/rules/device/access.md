---
code:
  - regforge/resolution/device/access.py
  - regforge/resolution/device/peripheral/register/field/field.py
  - regforge/resolution/device/peripheral/register/field/enum_set/enum_usage.py
  - regforge/readers/svd/choice_parser.py
  - regforge/ir/device/access.py
  - regforge/writers/html/device/peripheral/register/access.py
tests:
  - tests/resolution/device/test_access_resolution.py
  - tests/resolution/device/peripheral/register/field/test_field_resolution.py
  - tests/resolution/device/peripheral/register/field/enum_set/test_enum_usage_resolution.py
  - tests/readers/svd/test_choice_parser.py
  - tests/readers/svd/device/test_access_parser.py
---

# Access permissions

`access` specifies the operations allowed on a register or field.

| Value | Read | Write |
|---|---|---|
| `read-only` | Yes | No |
| `write-only` | No | Yes |
| `read-write` | Yes | Yes |
| `writeOnce` | No | Once after reset |
| `read-writeOnce` | Yes | Once after reset |

A field inherits its register's access unless it declares its own. A
read-only status field inside a read-write register is valid. A writable
field inside a read-only register produces a warning.

## Validation

- A read-only field with a write-only enumeration produces a warning. The reverse also applies.
- A case mismatch such as `read-writeonce` produces a warning and resolves to `read-writeOnce`.
- An unknown value such as `write` produces a warning. The [default access](defaults.md) then applies.

[Register and field access](peripheral/register/side-effects.md) describes
actions such as clearing a flag on read.

[CMSIS-SVD](../formats/svd.md#register) · [HTML reference](../targets/html.md) · [C header](../targets/c.md#type-and-qualifiers)
