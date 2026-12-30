---
code:
  - regforge/naming/
  - regforge/resolution/device/peripheral/peripheral.py
  - regforge/families/grouping.py
  - regforge/validation/names.py
tests:
  - tests/naming/
  - tests/resolution/device/peripheral/test_name_affixes.py
  - tests/families/test_header_struct_name.py
  - tests/families/test_type_name_collisions.py
  - tests/validation/test_names.py
  - tests/writers/html/test_html_writer.py
---

# Naming rules

[Hardware paths](#hardware-paths) · [Register prefixes and suffixes](#register-prefixes-and-suffixes) · [Type names](#type-names) · [Duplicate names](#duplicate-register-names)

## Hardware paths

`DMA.CH.CTRL` identifies register `CTRL` inside cluster `CH` of peripheral `DMA`.
A field adds another part to a path. An underscore inside a name stays
part of that name. `DMA.CH_CTRL` is a different register.

<a id="who-decides-each-name"></a>

## Name resolution

| Step | Decision | Example |
|---|---|---|
| Resolution | Which elements exist and how they relate | `R%s` creates two registers when `dim=2`. A fixed interrupt stays with the first peripheral copy. |
| Naming | How to spell a hardware name and avoid conflicts | Labels `A,B` give `RA` and `RB`. A cluster called `DR_Cal` reserves that name when naming a view. |
| Validation | Whether the hardware declarations agree | A 4-unit register with stride 8 leaves 4 units between elements. |
| [HTML and C writers](output-names.md) | How to display or access the same hardware | HTML links to `#DMA.CH.CTRL`. The default C header uses `DC_DMA_CH_CTRL(ch_index)`. |

In [DemoMCU](../../targets/html.md#read-an-array), one template defines two peripherals.

| Where | Name | Meaning |
|---|---|---|
| [SVD](../../formats/svd.md#arrays) | `PWM%s` | Replace `%s` with `A` and `B` to get `PWMA` and `PWMB` |
| HTML | `PWMA.DT0` | Register `DT0` inside `PWMA` |
| [C type](../../targets/c.md#type-names) | `dc_pwm_t` | Struct shared by both peripherals |
| [C macro](../../targets/c.md#instance-names) | `DC_PWMA_DT0` | Access to that register |

## Register prefixes and suffixes

Regforge expands [arrays](arrays.md), resolves [inheritance](derived.md) and
[alternate views](alternates.md), then adds the peripheral's prefix and suffix once.

| Input | Register name |
|---|---|
| `CTRL` with `prependToName=UART_` and `appendToName=_REG` | `UART_CTRL_REG` |
| `CH.CTRL` with the same settings | `CH.UART_CTRL_REG` |
| `R%s` with labels `A,B` and prefix `P_` | `P_RA`, `P_RB` |
| Two `DR` registers, one in group `Cal`, with prefix `P_` | `P_DR`, `P_DR_Cal` |

- Separators are literal. Prefix `UART` plus `CTRL` gives `UARTCTRL`.
- Cluster and field names stay unchanged. HTML shows `displayName` beside the register name.
- A derived peripheral inherits each missing or blank affix independently. `WDT1` declares `RELOAD` and inherits `WDT_`, giving `WDT1.WDT_RELOAD`.

## Type names

In [CMSIS-SVD](https://open-cmsis-pack.github.io/svd-spec/latest/elem_peripherals.html),
`groupName` labels a group and `headerStructName` requests a C type name.
Regforge checks [which members can share a type](families.md).
Examples below omit the device prefix. With `headerDefinitionsPrefix=DC_`,
`uart_t` becomes `dc_uart_t`.

## Type name precedence

For an unsplit family, take the first nonblank name in this table.

| Priority | Example | C type |
|---|---|---|
| 1. `headerStructName` | `CAN_NODE0` requests `CAN_NODE` in group `CAN` | `can_node_t` |
| 2. `dimName` | `UART%s` requests `Serial` | `serial_t` |
| 3. Base peripheral's `groupName` | `UART0` in group `UART` | `uart_t` |
| 4. Template name without the placeholder | `PWM%s` | `pwm_t` |
| 5. Base peripheral's name | `ADC0` | `adc0_t` |

A derived peripheral inherits the base's type request only when it inherits the
layout and has no request of its own. See the [CAN example](../../targets/c.md#naming-precedence).

## Split groups

Each set keeps its requested type name if present. For the group label, apply the first matching rule.

| Which set gets the label? | Example |
|---|---|
| Contains an instance named like the group, ignoring case | [`FPU`](../../targets/c.md#one-group-becoming-two-types) gets `fpu_t`, even if its set is smaller. |
| Largest set | `TIM2` and `TIM3` share `tim_t`. `TIM1` has an extra register and gets `tim1_t`. |
| First declared set | For a tie between `A` and `B` in group `G`, declaring `A` first gives it `g_t`. |

Other sets use their [defining peripheral](families.md#defining-peripheral).

## Unique type names

C type names use lowercase. Reserve family names first, then [instance aliases](../../targets/c.md#aliases), then cluster types.

- If unrelated `X` and `Y` both request `SHARED`, the first gets `shared_t`. The second tries `y_t`, then `shared_2_t`, `shared_3_t` and so on.
- Even one instance can get an alias such as `typedef uart_t uart0_t;`. Skip names already in use.

## Cluster types

Append the first available name to the parent type stem. Try `headerStructName`, `dimName`, then the template stem or cluster name.

| Cluster in `DMA` | C type | Member |
|---|---|---|
| `CH` | `dma_ch_t` | `CH` |
| `CH` with `headerStructName=CHANNEL` | `dma_channel_t` | `CH` |
| `SUB` inside that renamed cluster | `dma_channel_sub_t` | `SUB` |
| `CH%s` with `dimName=Port` | `dma_port_t` | `CH0`, `CH1` |

[Clusters](cluster/clusters.md) with matching type names and shapes share a
definition. On conflict, try the member name, then a numeric suffix.

## Duplicate register names

Peripheral names must be unique in the device. Register and cluster names must
be unique within their block. Both `CH0.CTRL` and `CH1.CTRL` are valid.

| Conflict | Result |
|---|---|
| A generated alternate would reuse a register or cluster named `DR_Cal` | Try `DR_Cal_2`, skipping names already taken in any case. [See the shared suffix example](output-names.md#one-register-name). |
| A literal `R0` and `R%s` both produce `R0` | Report both offsets. HTML keeps both labels with links `#P.R0` and `#P.R0:2`. |
| `P.CH.CTRL` and `P.CH_CTRL` both produce `P_CH_CTRL` | HTML keeps separate paths. C generation stops with exit code 4. |

[CMSIS-SVD](../../formats/svd.md#peripheral) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md)
