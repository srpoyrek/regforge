<a id="regforge-rules"></a>

# Register map guide

Read `DMA.CH.CTRL` from left to right. `DMA` is a peripheral, `CH` is a cluster
inside it, and `CTRL` is a register in that cluster. A field names one or more
bits in a register. Its enumerated values describe what the bit patterns mean.

<a id="rules"></a>

## Naming rules

| Question | Example | Read |
|---|---|---|
| How is a hardware name chosen? | `RELOAD` inherits `WDT_` and becomes `WDT_RELOAD` | [Hardware names](device/peripheral/naming.md) |
| Why do two peripherals share a type? | `PWMA` and `PWMB` both use `dc_pwm_t` | [Families and types](device/peripheral/families.md) |
| Why do the labels look different in a header? | `PWMA.DT0` becomes `DC_PWMA_DT0` | [HTML and C conventions](device/peripheral/output-names.md) |

## Subsystems

| Hardware | What it describes | Pages |
|---|---|---|
| Device and CPU | Bus width, address units, processor and capabilities | [Device and CPU](device/device.md) |
| Peripheral | A block at a base address and the events it raises | [Address blocks](device/peripheral/address-blocks.md), [interrupts](device/peripheral/interrupts.md) |
| Cluster | A set of registers or nested clusters, such as a DMA channel | [Clusters](device/peripheral/cluster/clusters.md) |
| Register | A word with a width, storage type and read or write behavior | [Bits](device/peripheral/register/bits.md), [data types](device/peripheral/register/data-types.md), [side effects and write constraints](device/peripheral/register/side-effects.md) |
| Field | Named bits and the values they represent | [Fields](device/peripheral/register/field/fields.md), [enumerated values](device/peripheral/register/field/enum_set/enums.md) |

## Concepts

| If the source says… | Meaning | Read |
|---|---|---|
| `PWM%s` with `dim=2` and labels `A,B` | Create two instances. `DimOrigin` records where each came from. `ArrayGroup` shows them together. | [Arrays and copies](device/peripheral/arrays.md#copies-and-views) |
| `DT0` and `DTR0` share offset `0x20` | Two ways to interpret the same location | [Alternate views](device/peripheral/alternates.md) |
| `derivedFrom="UART0"` | Reuse a declaration and apply local overrides | [Inheritance](device/peripheral/derived.md) |
| The register omits its size | Look up the enclosing hardware for a default | [Defaults](device/defaults.md) |
| A read-only register contains a writable field | Check whether the field can be written | [Access](device/access.md) |
| The register offset is `4` | Convert address units to bytes using the device settings | [Address math](device/address-math.md) |

## Input formats

[CMSIS-SVD](formats/svd.md) lists the XML elements regforge reads and the defaults it uses.

## Output targets

- [HTML](targets/html.md) includes the DemoMCU preview and source file.
- [C](targets/c.md) covers typedefs, layout assertions and macros. See also [header structure](device/structure.md).

## Findings

A warning means a declaration needs review. For example, a register wider than
the bus may require multiple transfers. An error means declarations conflict,
such as two fields claiming the same bit. Check the terminal even when the
[HTML reference](targets/html.md) opens.
