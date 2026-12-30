# Array rules

**Read from:** [`dim`, `dimIncrement`, `dimIndex`](../../formats/svd.md#arrays) &nbsp;·&nbsp; **Emitted as:** [HTML register entries](../../targets/html.md) and [C array members](../../targets/c.md#array-members)

An element that exists several times over is written once, as a template, with
`dim` saying how many copies, `dimIncrement` how far apart, and `%s` in the
name where each copy's label goes. The three values mean the same thing on a
peripheral, a cluster, a register and a field.

Code: `regforge/readers/svd/device/peripheral/dim.py`,
`regforge/resolve.py` (`expand_dim`), `regforge/ir/device/peripheral/dim_origin.py`,
`regforge/ir/device/peripheral/array_group.py`, `regforge/resolution/device/peripheral/dim.py`,
`regforge/resolution/device/peripheral/dim_origin.py`,
`regforge/resolution/device/peripheral/array_group.py`,
`regforge/writers/html/device/peripheral/array_group.py`,
`regforge/layout.py`, `regforge/check.py`.

Tests: `tests/readers/svd/whole_file/test_dim.py`,
`tests/resolve/test_dim.py`, `tests/resolve/test_dim_origin.py`,
`tests/ir/device/peripheral/test_array_group.py`, `tests/resolution/device/peripheral/test_dim_resolution.py`,
`tests/resolution/device/peripheral/test_dim_origin_resolution.py`,
`tests/resolution/device/peripheral/test_array_group_resolution.py`,
`tests/writers/html/device/peripheral/test_array_group_html.py`,
`tests/core/test_layout.py`,
`tests/check/test_address_math.py`, `tests/writers/c/test_arrays.py`,
`tests/writers/html/device/peripheral/test_dim_html.py`.

## Copies and views

In [DemoMCU](../../targets/html.md#registers-to-explore), the peripheral `PWMA`
declares one template `DT%s` with `dim=2`, starting at offset `0x20` with
`dimIncrement=8`. The SVD also gives each word a raw view called `DTR%s`
with `alternateRegister` set to `DT%s`.

| Offset | From `DT%s` | From `DTR%s` |
|---|---|---|
| `0x20` | `DT0` | `DTR0` |
| `0x28` | `DT1` | `DTR1` |

- **`Dim`** tells regforge to make two copies, eight address units apart.
- **`DimOrigin`** records where one copy came from. For `DT1`, the template
  is `DT%s`, the index is 1, the label is `"1"` and the original `Dim` is retained.
- **`ArrayGroup`** reads down a column. `array_groups(pwma.registers)` groups
  `DT0` with `DT1` by their template, and `DTR0` with `DTR1` by theirs.
  `compact()` also includes ordinary registers in the result. Both helpers
  compute a view on demand and leave the register list unchanged.
- **[`AlternateSet`](alternates.md)** reads across a row. `DT0` and `DTR0`
  describe the same word at `0x20`. The word at `0x28` has its own pair.

The [HTML reference](../../targets/html.md) shows separate **Arrays** rows for `DT%s` and `DTR%s`.
Select any of the four register names. Each entry identifies its copy number
and the other view at the same address. A [cluster](cluster/clusters.md)
such as `CH[%s]` stays as one array with its `Dim`. There are no individual
channel copies to carry a `DimOrigin` or form an `ArrayGroup`.

A name can appear in two different declarations. For example, one
`PIPE%sCTR` can declare indices 1–5 and a second can declare 6–9.
`DimOrigin` records the declaration's position among its siblings before
expansion. That keeps the two groups separate even in a peripheral that
inherits both. A label of `6` on the second declaration still means copy
number 0 there. When two declarations name different bases or alternate
registers, each starts matching copies at index 0.

## Rule 1: expansion runs first and only copies

Templates are expanded straight after parsing, before `derivedFrom` and before
defaults, so a `derivedFrom="UART1"` can name a copy of `UART%s`, and a derived
peripheral that is itself a template is split into shells before its base's
registers are copied into each.

Expansion checks the count, increment and labels before naming the copies.
A register may inherit its size from the device later. The check for whether
the increment fits that size runs after defaults have been resolved.

### Example

Input — read as [CMSIS-SVD](../../formats/svd.md#arrays):

```xml
<peripheral>
  <dim>4</dim><dimIncrement>0x400</dimIncrement>
  <name>UART%s</name><baseAddress>0x40000000</baseAddress>
```

Result, in the model:

| copy | name | baseAddress |
|---|---|---|
| 0 | `UART0` | `0x40000000` |
| 1 | `UART1` | `0x40000400` |
| 2 | `UART2` | `0x40000800` |
| 3 | `UART3` | `0x40000C00` |

Each copy gets its own deep copy of the registers, clusters, address blocks and
interrupts, and the copies replace the template at its position in the list.
Every copy remembers the template it came from, so a later report about one
copy can point at the one declaration behind all of them.

A template can also fail to be one:

| Written | Result |
|---|---|
| `<dim>` 1 | one copy, `UART0`; the placeholder is still substituted; no finding |
| `<dim>` 0 | nothing: the element is dropped; `WARNING` (it declares nothing) |
| `<dim>` without `<dimIncrement>` | the copies' addresses are unknown: one instance, `UART`, with the placeholder removed; `ERROR` |
| `<dimIncrement>` without `<dim>` | meaningless alone: ignored; `WARNING` from the reader |
| `<dimIncrement>` 0 | two or more copies share a position and report an `ERROR`. One copy has no neighbour to overlap |

## Rule 2: `NAME%s` is copies, `NAME[%s]` is an array

The spelling of the placeholder decides the shape:

| Written | Becomes | Emitted as [C](../../targets/c.md#array-members) |
|---|---|---|
| `DATA%s` | eight registers `DATA0`..`DATA7`, `dimIncrement` apart | eight ordinary members and macros |
| `DATA[%s]` | one register `DATA` that keeps its `dim` | `volatile uint32_t DATA[8];` and `DATA(data_index)` |
| `CH%s` (cluster) | eight clusters `CH0`..`CH7` sharing one type | eight members of `dma_ch_t` |
| `CH[%s]` (cluster) | one cluster `CH` that keeps its `dim` | `dma_ch_t CH[8];` and `CH_CTRL(ch_index)` |
| `CCI[%s]` alternate of `CC[%s]` | one array of unions, see [alternates.md](alternates.md) | `union { CC; CCI; } CC[4];` and `CCI(cc_index)` |
| `MODE%s` (field) | sixteen fields, `dimIncrement` **bits** apart | sixteen `_Pos` / `_Msk` pairs |
| `MODE[%s]` (field) | one field `MODE` that keeps its `dim` | `MODE_Pos(mode_index)` / `MODE_Msk(mode_index)` |
| `UART[%s]` (peripheral) | treated as `UART%s`, with a warning | separate instances |

A peripheral is an instance, not an array (`UART[0]` is not an identifier), so
array notation on one means copies.

### Example

Input — read as [CMSIS-SVD](../../formats/svd.md#register):

```xml
<register><dim>8</dim><dimIncrement>4</dimIncrement><name>DATA[%s]</name><addressOffset>0x10</addressOffset></register>
```

Output — emitted as [C](../../targets/c.md#array-members):

```c
volatile uint32_t DATA[FIFO_DATA_COUNT];   /* 0x10 */
#define FIFO_DATA_COUNT (8U)
#define FIFO_DATA(data_index) (FIFO->DATA[(data_index)])
```

Complete versions: [the whole SVD](../../formats/svd.md#a-peripheral-array-with-a-register-array)
and [the whole header](../../targets/c.md#a-peripheral-array-with-a-register-array).

## Rule 3: an array's stride must fit its element

| Array | Stride | Result |
|---|---|---|
| register `[%s]` | equal to the element size | one packed array member |
| register `[%s]` | larger than the element | not a packed array, so each element becomes a member of its own (`CH0`..`CH3`) with the holes as padding, and the `CH(ch_index)` macro steps by the true stride from the layout constants; `WARNING` |
| register, cluster or field, either spelling | smaller than one element | `ERROR` finding: the elements overlap; the layout refuses it too (`LayoutError`, exit 4) |
| cluster `[%s]` | larger than its contents | the element struct is padded to the stride and its size asserted |
| cluster `[%s]` | smaller than its contents | refused: `LayoutError`, and an `ERROR` finding |
| field `%s` copies | increment smaller than the width | `ERROR` at expansion (widths are known there); the copies are still made as written |
| field, either spelling | reaching past the register width (9 x 4 bits in a 32-bit register) | `ERROR` after defaults, copies collapsed into one line; the C writer refuses it rather than wrap the mask |

A single copy has no neighbour, so its step alone cannot cause an overlap.
The [address checks](../address-math.md#rule-4-addressunitbits-and-width-must-agree)
run once register sizes are known. The layout refusals above apply to C.
HTML still renders for inspection. If two elements of a field array cover
the same bit, the bit map shows the first declared element covering it.
For example, two 2-bit fields starting at bits 0 and 1 show `F[0]` on
bits 0 and 1 and `F[1]` on bit 2. The terminal reports the overlap.

## Rule 4: labels come from `dimIndex`, else from 0

`dimIndex` supplies the labels that replace `%s`, in the spellings the
[format page](../../formats/svd.md#arrays) lists. Absent, the copies are numbered
from 0. An array (`[%s]`) is indexed by the language, so a `dimIndex` on one
names nothing: it is ignored and reported.

A label ends an identifier in the output, and every copy must get a name of
its own, so the list is made usable before it is applied. `dim` is the
authority on the count:

| Case | Result |
|---|---|
| two `%s` in the name (`PORT%s_PIN%s`) | every occurrence takes the same label (`PORT0_PIN0`); `WARNING` |
| fewer labels than `dim` (`0,1,2` for 4) | missing labels take their index: `0,1,2,3`; `WARNING` |
| more labels than `dim` | the extra labels are dropped; `WARNING` |
| a reversed range (`3-0`) | read as `0-3`; `WARNING` from the reader |
| a label that is not an identifier tail (`1.5`, `a b`) | rewritten with underscores (`1_5`, `a_b`), or its index when nothing is left; `WARNING` |
| repeated labels (`0,0,1`) | two copies cannot share a name: `ERROR`, and the whole list falls back to `0..N-1` |

```xml
<dim>3</dim><dimIncrement>0x1000</dimIncrement><dimIndex>A,B,C</dimIndex>
<name>GPIO%s</name><baseAddress>0x50000000</baseAddress>
```

gives `GPIOA` at `0x50000000`, `GPIOB` at `0x50001000`, `GPIOC` at `0x50002000`.

## Rule 5: peripheral copies form one family

Copies of `UART%s` take the pattern's stem, `UART`, as their `groupName` when
the template declares none, so [families.md](families.md) merges them into one
type with four instances instead of emitting four identical structs. A declared
`groupName` or `headerStructName` still wins, as in [naming.md](naming.md).

Interrupts follow the placeholder:

| Written | Result |
|---|---|
| `<interrupt><name>UART%s_IRQ</name><value>20</value>` | one interrupt per copy, `UART0_IRQ`..`UART3_IRQ`, all on vector 20. The vector is shared, and each instance says so, as in [interrupts.md](interrupts.md#rule-3-one-vector-used-by-several-peripherals-appears-once); no finding |
| `<interrupt><name>UART_IRQ</name><value>20</value>` | copy 0 keeps it; the others have no vector of their own; `WARNING`, the same finding `derivedFrom` gets for an inherited vector |
| a vector that should step per copy | there is no increment for vector values in the spec, and none is invented. List the copies by hand |

## Rule 6: `dimName` names the type, `dimArrayIndex` names the indices

`dimName` is a name for the type the copies share. It ranks below
`headerStructName` and above `groupName` in [naming.md](naming.md), for a
peripheral template and for a cluster, whether the cluster is copies (`CH%s`)
or kept as an array (`CH[%s]`). On a register or field it names nothing, since
neither has a type of its own.

`dimIndex` supplies text for a copy's **name**.
`dimArrayIndex` gives a symbolic name to an **index**. In DemoMCU, the
`DMA.CH` cluster has four channels. The SVD names just two of them.

```xml
<dim>4</dim>
<dimIncrement>0x10</dimIncrement>
<dimArrayIndex>
  <headerEnumName>ChannelIndex</headerEnumName>
  <enumeratedValue><name>RX</name><value>0</value></enumeratedValue>
  <enumeratedValue><name>TX</name><value>1</value></enumeratedValue>
</dimArrayIndex>
<name>CH[%s]</name>
```

The HTML row shows `CH[0…3]`, `ChannelIndex`, `[0] RX` and `[1] TX`.
Indices 2 and 3 are valid too. Each value must identify one index between
0 and `dim - 1`. An out-of-range number or wildcard is an error. Repeated
names and multiple names for one value produce warnings. An entry without
a number is skipped with a reader warning.

The [C writer](../../targets/c.md#array-members) emits index constants for a
kept register or cluster array. A template expanded into separate members
already gives each member a name, so C omits these constants there.

```c
/* DMA.CH[4] index names (dimArrayIndex) */
#define DC_DMA_CH_RX (0U)  /* Receive channel */
#define DC_DMA_CH_TX (1U)  /* Transmit channel */
```

## Rule 7: copies are checked like anything written out, and reported as copies

Each group is checked within its parent. A missing copy produces a warning.
Inconsistent origins, repeated or out-of-range copy numbers, incorrect labels
and positions that disagree with the declared step are errors. For example,
`DT0` at `0x20` with a step of 8 puts `DT1` at `0x28`.

After expansion a copy is an ordinary peripheral, cluster, register or field,
so every check in [address-blocks.md](address-blocks.md) and
[address-math.md](../address-math.md) sees it. What changes is the report:

| Case | Report |
|---|---|
| copies running past the `addressBlock` (`DATA%s` sixteen times in a `0x20` block) | one finding: `FIFO.DATA%s: DATA8..DATA15 (8 of its 16 copies, from offset 0x20) lie outside ...` |
| two copies overlapping each other (stride smaller than the footprint) | `ERROR`, ending `both expanded from one <dim> declaration (UART%s): its dimIncrement is smaller than the footprint` |
| the last copy running into another peripheral | `ERROR`, ending `UART3 was expanded from UART%s`, since the base peripheral looks fine by eye |
| a copy past `0xFFFFFFFF` (`baseAddress` `0xFFFFF000`, stride `0x1000`) | `ERROR`: regforge assumes 32-bit addresses today, and the C writer refuses the device rather than wrap the literal |

`dimIncrement` is in address units, like `addressOffset`: on a 16-bit-unit
device an increment of 2 is 4 bytes. It is converted where offsets are, never
assumed to be bytes.

## Rule 8: `derivedFrom` and `dim` together

Expansion runs before `derivedFrom`, so a derived peripheral can name a copy,
and a derived peripheral that is itself a template is split into shells
before its base's registers are copied into each. Partial dimensions can
follow a chain of base templates, including ones declared later in the file.
A cycle without a count produces an error.

| Case | Result |
|---|---|
| `derivedFrom="UART1"` where `UART1` is a copy of `UART%s` | resolves; no finding |
| `derivedFrom="UART%s"`, the template itself | the template is gone once expanded, so the reference means its copies: resolved to the first copy, `UART0`, and re-pointed at it; `WARNING` |
| `dim` on the derived peripheral | three shells, each then inheriting the base's registers |
| base has `dim`, derived declares its own | the derived's own `dim` is used; no finding |
| derived declares only `dimIncrement`, `dimIndex`, `dimName` or `dimArrayIndex` | a partial `dim`: `dim` and whatever else is unsaid come from the base template, the derived stride wins; no finding. A base with no `dim` to give is an `ERROR`, and the derived peripheral stays one instance |
| `derivedFrom` on a register naming a template (`PMUX0_%s`) | the same ordering rule: a copy takes the copy of the same index, any other register the first copy with a `WARNING`; see [derived.md](derived.md#rule-4-a-base-that-is-a-template) |

## Corner cases

| Case | Result |
|---|---|
| `%s` in a register’s `displayName` | Each copy gets its label, so `Channel %s` becomes `Channel A` for label `A`. A kept array drops the placeholder. |
| `%s` in the description | Left as written. The spec substitutes in `name` (and `displayName`) only. |
| `%s` without `dim`, a negative `dim` | Refused when the file is read; see [formats/svd.md](../../formats/svd.md#arrays). |
| `dim` on a name without `%s` | Accepted with a warning. Every copy would be one identifier, so the index (or `dimIndex` label) is appended: `UART` with `dim` 4 becomes `UART0`..`UART3`. Put `%s` in the name to choose where it goes. |
| `derivedFrom` naming the template (`UART%s`) | Resolves to the first copy with a warning, as in Rule 8. Name a specific copy to avoid the warning. |
| Running expansion twice | No change. Copies carry no `dim`, and a kept array's `dim` is flagged as one, so neither is a template any more. |
| A stem with a dangling underscore (`PORT_%s`) | `PORT`. |
