---
code:
  - regforge/readers/svd/device/peripheral/dim.py
  - regforge/naming/device/peripheral/dim.py
  - regforge/resolution/device/peripheral/peripheral.py
  - regforge/ir/device/peripheral/dim_origin.py
  - regforge/ir/device/peripheral/array_group.py
  - regforge/resolution/device/peripheral/dim.py
  - regforge/validation/device/peripheral/dim_origin.py
  - regforge/validation/device/peripheral/array_group.py
  - regforge/writers/html/device/peripheral/array_group.py
  - regforge/layout/block.py
  - regforge/validation/device/device.py
  - regforge/geometry/device/peripheral/register/register.py
  - regforge/resolution/device/peripheral/cluster/cluster.py
tests:
  - tests/readers/svd/whole_file/test_dim.py
  - tests/resolution/device/peripheral/test_expansion.py
  - tests/resolution/device/peripheral/test_origins.py
  - tests/ir/device/peripheral/test_array_group.py
  - tests/resolution/device/peripheral/test_dim_resolution.py
  - tests/validation/device/peripheral/test_dim_origin.py
  - tests/validation/device/peripheral/test_array_group.py
  - tests/writers/html/device/peripheral/test_array_group_html.py
  - tests/layout/test_block.py
  - tests/validation/device/test_device.py
  - tests/writers/c/test_arrays.py
  - tests/writers/html/device/peripheral/test_dim_html.py
  - tests/geometry/device/peripheral/register/test_register.py
---

# Arrays and copies

One declaration can describe several instances. `dim` sets the count.
`dimIncrement` sets the distance between starts, in bits for fields and
address units for peripherals, clusters and registers.

## Copies and views

| Term | Example | Meaning |
|---|---|---|
| `Dim` | `PWM%s`, count 2, step `0x100`, labels `A,B` | Instructions for repeating the peripheral |
| `DimOrigin` | `PWMB` came from `PWM%s` at index 1 | Source declaration and position of one copy |
| `ArrayGroup` | `PWM%s` → `PWMA`, `PWMB` | The copies of one declaration shown together in HTML |
| [Alternate views](alternates.md) | `PWMA.DT0` and `PWMA.DTR0` at offset `0x20` | Two interpretations of one address |

In [DemoMCU](../../targets/html.md#read-an-array), `DT1` starts eight units
after `DT0`. Moving from `DT0` to `DTR0` changes the view at the same address.

## Template syntax

| SVD name | Count | Result |
|---|---|---|
| `R%s` | 3 | `R0`, `R1`, `R2` |
| `R[%s]` | 3 | One indexed register `R` with indices 0 through 2 |
| `CH[%s]` | 4 | Four indexed [clusters](cluster/clusters.md) |
| `UART[%s]` | 2 | `UART0` and `UART1` with a warning. Peripherals always expand. |

`dimIndex` supplies copy labels. Without it, labels start at zero.
Indexed arrays use numeric positions. `dimArrayIndex` can name positions,
such as `RX=0` and `TX=1`. `dimName` supplies a type name for a peripheral
or cluster. It does not change the member names.

## Stride and size

An array's span is `(count − 1) × step + element size`. A count of four,
a step of eight and a size of four give a span of 28 address units.

| Condition | Result |
|---|---|
| Step equals element size | Consecutive elements |
| Step exceeds register size | Warning with the gap size. C emits separate members and an indexed accessor. |
| Step exceeds cluster contents | The C struct includes padding to match the step. |
| Step smaller than element size with multiple copies | Overlap error |
| Field exceeds the register width | Error naming the field or affected copies |

## Invalid declarations

| Input | Result |
|---|---|
| Zero count | Warning. No copies are emitted. |
| Missing increment | Error. One element remains. |
| Missing `%s` | Warning. The label is appended. |
| Too few or too many labels | Warning. Missing positions use numbers and extra labels are dropped. |
| Repeated labels | Error. Numeric labels replace the duplicates. |

Expansion precedes [inheritance](derived.md). Copies retain the source
template for matching references. [Interrupts](interrupts.md) follow their
own declarations on each peripheral.

[Example SVD](../../formats/svd.md#a-peripheral-array-with-a-register-array) · [Generated C](../../targets/c.md#a-peripheral-array-with-a-register-array)

[CMSIS-SVD](../../formats/svd.md#arrays) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md#array-members)
