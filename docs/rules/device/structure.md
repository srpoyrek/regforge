---
code:
  - regforge/writers/templates/c/header.h.j2
  - regforge/pipeline.py
tests:
  - tests/writers/c/test_structure.py
  - tests/test_pipeline.py
---

# C header structure

| Section | Contents |
|---|---|
| File header | Device identification, source and generation details |
| Guard and includes | Header guard and standard integer types |
| Compiler compatibility | Portable assertions and inline helpers |
| Device and CPU | Bus width, processor capabilities and build checks |
| Interrupts | Vector constants and applicable NVIC helpers |
| Peripherals | Layouts, instance addresses, register accessors and field constants |

## Peripheral sections

Each [family](peripheral/families.md) has one layout. The header declares
nested cluster types before the enclosing struct. Compile-time checks compare
member offsets, array strides and known sizes with the declared hardware map.

Instance aliases and addresses follow the shared type. For example,
`DC_PWMA` and `DC_PWMB` use `dc_pwm_t` at different addresses.

[CMSIS-SVD](../formats/svd.md#device) · [HTML reference](../targets/html.md) · [C header](../targets/c.md#file-order)
