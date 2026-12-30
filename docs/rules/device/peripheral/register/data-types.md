---
code:
  - regforge/resolution/device/peripheral/register/data_type.py
  - regforge/resolution/collector.py
  - regforge/ir/device/peripheral/register/data_type.py
  - regforge/readers/svd/device/peripheral/register/data_type.py
  - regforge/writers/html/device/peripheral/register/data_type.py
  - regforge/writers/html/device/peripheral/register/register.py
tests:
  - tests/resolution/device/peripheral/register/test_data_type_resolution.py
  - tests/resolution/test_collector.py
  - tests/readers/svd/device/peripheral/register/test_data_type_parser.py
  - tests/writers/html/device/peripheral/register/test_data_type_html.py
  - tests/writers/html/device/peripheral/register/test_register_html.py
---

# Register data types

`dataType` describes the vendor's intended type. The register's resolved
`size` determines the width of the C member.

| Register size | Declared type | Result |
|---|---|---|
| 32 bits | `uint32_t` or `int32_t` | Widths match |
| 32 bits | `uint16_t` | Warning. The type is 16 bits wide. |
| 32 bits | `uint8_t *` | No width comparison. Pointer size depends on the processor. |

HTML displays the declared type. The C writer uses unsigned fixed-width
storage and adds `const` for a read-only register. C generation requires
a supported width of 8, 16, 32 or 64 bits.

[CMSIS-SVD](../../../formats/svd.md#register) · [HTML reference](../../../targets/html.md) · [C header](../../../targets/c.md#type-and-qualifiers)
