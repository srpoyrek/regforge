---
code:
  - regforge/naming/identifier.py
  - regforge/naming/collision.py
  - regforge/writers/html/naming.py
  - regforge/writers/c/naming.py
  - regforge/writers/c/convention.py
tests:
  - tests/naming/test_identifier.py
  - tests/naming/test_collision.py
  - tests/writers/html/test_naming.py
  - tests/writers/c/test_naming.py
  - tests/writers/c/test_convention.py
---

# HTML and C conventions

Regforge resolves a hardware name once. Each writer decides how to show it.
In the [DemoMCU SVD](../../formats/svd.md#arrays), `PWM%s` expands to `PWMA`
and `PWMB`. The [family](families.md) is `PWM` and the C prefix is `DC_`.

| Hardware | [HTML](../../targets/html.md) | [Default C header](../../targets/c.md) |
|---|---|---|
| Peripheral `PWMA` | `PWMA` | `DC_PWMA` |
| Register `DT0` | `#PWMA.DT0` | `DC_PWMA_DT0` |
| Channel control | `#DMA.CH.CTRL` | `DC_DMA_CH_CTRL(ch_index)` |
| Two instances of `PWM` | Separate pages for `PWMA` and `PWMB` | Shared type `dc_pwm_t` |

## One register name

A plain `DR` and a second `DR` in group `Cal` would normally give `DR` and
`DR_Cal`. Suppose `DR_Cal` and `DR_CAL_2` are already declared. Regforge
reserves both spellings before naming the new view and ignores case for this
check. The next available name is **`DR_Cal_3`**.

| Where | Result in peripheral `P` with no device prefix |
|---|---|
| Resolved register | `DR_Cal_3` |
| HTML link | `#P.DR_Cal_3` |
| C member access | `P->DR.DR_Cal_3` |
| C macro | `P_DR_CAL_3` |

The suffix is part of the [shared register name](naming.md#duplicate-register-names).
Only the macro changes case.

## Links and conflicts

- HTML keeps a register's `displayName` beside its hardware path. Spaces in a link become underscores.
- If two declarations both yield `P.R0`, validation reports the duplicate. HTML keeps both links, `#P.R0` and `#P.R0:2`.
- `P.CH.CTRL` and `P.CH_CTRL` are distinct paths. Both give `P_CH_CTRL` in the default C convention. The C writer names both paths in the error and the CLI exits with code 4.

## C spelling

The default [C convention](../../targets/c.md#type-names) keeps the device prefix
as written on instance macros. Types use lowercase and end in `_t`. Array
parameters use lowercase and end in `_index`.

## Python example

To change `dc_pwm_t` to `dc_pwm_regs` in a Python application, override the
type suffix. The HTML links and the default CLI output stay the same.

```python
from regforge.writers.c import CConvention, CWriter


class RegisterTypes(CConvention):
    def typedef(self, stem: str) -> str:
        return f"{stem}_regs"


writer = CWriter(convention=RegisterTypes())
```

Use `writer.render(device)` with a resolved device. Keep numeric suffixes
distinct so the writer can resolve collisions.

[CMSIS-SVD](../../formats/svd.md#peripheral) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md)
