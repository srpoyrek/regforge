---
code:
  - regforge/resolution/device/peripheral/peripheral.py
  - regforge/resolution/device/peripheral/register/register.py
  - regforge/resolution/device/peripheral/register/field/enum_set/enum_set.py
tests:
  - tests/resolution/device/peripheral/register/test_register_resolution.py
  - tests/resolution/device/peripheral/register/field/enum_set/test_enum_set_resolution.py
  - tests/readers/svd/device/peripheral/register/test_register_parser.py
---

# Inheritance

`derivedFrom` reuses a declaration. The derived element keeps its own
identity and can override supported properties.

## Peripherals

`UART1` can reuse `UART0`'s register layout at a different base address.
If `UART1` declares registers or clusters, it keeps that layout. Otherwise
it inherits the base layout, missing address blocks, type request and defaults.
Missing register prefixes and suffixes inherit independently in either case.
Each peripheral declares its own [interrupts](interrupts.md).

## Registers

A derived register keeps its name, offset, repetition and alternate declaration.
Missing size, access, reset information, description, display name, data type,
protection, read and write behavior and fields come from the base. A field with
the same name replaces the inherited field. Additional fields follow it.

| Reference | Lookup |
|---|---|
| `CTRL` | Local block, then the peripheral root |
| `CH.CTRL` | A register in a cluster |
| `PORT.CH.CTRL` | A path starting at another peripheral |
| `CC[%s]` | The retained array `CC` |
| `CH%s` | Copies of the declaration `CH%s` |

Two templates with equal counts pair copies by index. A single derived
register or a mismatched count uses the first source copy with a warning.

## Enumerated values

A derived set can name another set directly or include the enclosing field,
register, cluster and peripheral. The closest match wins. Ties produce a
warning and select the first matching declaration.

For example, `R%s.F.Mode` matches sets on `R0` and `R1` created by `R%s`.
A separate register named `RESETS` cannot supply the values, regardless
of declaration order. The same rule applies to nested template references.

## Unresolved references

Missing bases, self-references and cycles produce warnings. Cluster-level
`derivedFrom` produces a warning and leaves the cluster as declared.

[CMSIS-SVD](../../formats/svd.md#derived-registers) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md#register-members)
