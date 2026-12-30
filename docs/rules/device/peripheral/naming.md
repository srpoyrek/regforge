# Naming rules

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

- Include separators yourself. Prefix `UART` plus `CTRL` gives `UARTCTRL`.
- Cluster and field names stay unchanged. HTML shows `displayName` beside the register name.
- A derived peripheral inherits each missing or blank affix independently. `WDT1` declares `RELOAD` and inherits `WDT_`, giving `WDT1.WDT_RELOAD`.

## Type names

In [CMSIS-SVD](https://open-cmsis-pack.github.io/svd-spec/latest/elem_peripherals.html),
`groupName` labels a group and `headerStructName` requests a C type name.
Regforge checks [which members can share a type](families.md).
Examples below omit the device prefix. With `headerDefinitionsPrefix=DC_`,
`uart_t` becomes `dc_uart_t`.

## Rule 1: type name precedence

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

## Rule 2: naming the types when one group becomes several

Each set keeps its requested type name if present. For the group label, apply the first matching rule.

| Which set gets the label? | Example |
|---|---|
| Contains an instance named like the group, ignoring case | [`FPU`](../../targets/c.md#one-group-becoming-two-types) gets `fpu_t`, even if its set is smaller. |
| Largest set | `TIM2` and `TIM3` share `tim_t`. `TIM1` has an extra register and gets `tim1_t`. |
| First declared set | For a tie between `A` and `B` in group `G`, declaring `A` first gives it `g_t`. |

Other sets use their [defining peripheral](families.md#rule-4-which-peripheral-defines-the-type).

## Rule 3: every emitted type name is unique

C type names use lowercase. Reserve family names first, then [instance aliases](../../targets/c.md#aliases), then cluster types.

- If unrelated `X` and `Y` both request `SHARED`, the first gets `shared_t`. The second tries `y_t`, then `shared_2_t`, `shared_3_t` and so on.
- Even one instance can get an alias such as `typedef uart_t uart0_t;`. Skip names already in use.

## Rule 4: a cluster's type is named inside its family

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
| A generated alternate would reuse `DR_Cal` | Keep the original. Name the new view `DR_Cal_2`. |
| A literal `R0` and `R%s` both produce `R0` | Report both offsets. HTML keeps both labels with links `#P.R0` and `#P.R0:2`. |
| `P.CH.CTRL` and `P.CH_CTRL` both produce `P_CH_CTRL` | HTML keeps separate paths. C generation stops with exit code 4. |

Code: `regforge/resolve.py`, `regforge/families.py`, `regforge/check.py`, `regforge/writers/c.py`, `regforge/writers/html/device/device_facts.py`.

Tests: `tests/resolve/test_name_affixes.py`, `tests/core/test_header_struct_name.py`, `tests/core/test_type_name_collisions.py`, `tests/check/test_names.py`, `tests/writers/html/test_html_writer.py`.
