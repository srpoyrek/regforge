---
code:
  - regforge/naming/device/peripheral/family.py
  - regforge/families/grouping.py
  - regforge/validation/device/peripheral/peripheral.py
  - regforge/families/signature.py
tests:
  - tests/naming/device/peripheral/test_family.py
  - tests/families/test_grouping.py
  - tests/families/test_header_struct_name.py
  - tests/families/test_type_name_collisions.py
  - tests/validation/device/peripheral/test_group_divergence.py
  - tests/families/test_signature.py
---

<a id="family-rules"></a>

# Families and types

A **family** is a set of peripherals that share a C struct. For example,
`UART0` and `UART1` can both use `uart_t` at different base addresses.
HTML shows both peripherals separately.

## Group selection

Follow `derivedFrom` back to the original peripheral. Use its `groupName`,
or its name if the group is blank. The group label is case-sensitive.

| Input | Candidate group |
|---|---|
| `UART0` declares `groupName=UART` | `UART` |
| `UART1` derives from `UART0` and declares `groupName=OTHER` | `UART` |
| `PWM%s` expands to `PWMA` and `PWMB` without an explicit group | `PWM` |
| `ADC1` derives from ungrouped `ADC0` | `ADC0` |

A reference to an expanded template selects its first copy with a warning.
A missing base or cycle also produces a warning. Existing registers stay in place.
See the [UART example](../../targets/c.md#two-peripherals-sharing-one-type).

## Layout compatibility

Within a candidate group, compare the layout and the requested type names.

| What must match | Example that separates two types |
|---|---|
| Final register names, offsets, sizes, access, arrays and alternate views | Only `TIM1` has `RCR` |
| Cluster names, offsets, array shapes and contents at every depth | One channel includes an extra register |
| Address block offsets, sizes and uses | `UART0` owns `0x400` bytes and `UART1` owns `0x100` |
| Requested peripheral and nested cluster types | One peripheral requests `TEE` and the other requests `OTHER` |

Descriptions, base addresses, field labels and reset values can differ.
Equal type requests alone never merge unrelated groups.
See [how each type gets its name](naming.md#split-groups).

## Split groups

The CLI compares layouts under each peripheral's own nonempty group label.
A difference produces a warning naming the first different register, cluster
or address block. A derived peripheral without that label can still split
from its base without this warning.

The C header explains each split. A change in type request alone produces a
header note without a layout warning. For example, two identical layouts
with different `headerStructName` values get separate structs.

## Defining peripheral

Use the first member in the set without a `derivedFrom`. If every member
is derived, use the first member in the set. Its registers and blocks define
the struct. The [naming rules](naming.md) decide the type name separately.

[CMSIS-SVD](../../formats/svd.md#peripheral) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md)
