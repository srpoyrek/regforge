# CMSIS-SVD

A CMSIS-SVD file describes the registers on one device. Use
`regforge device.svd -o device.html` to inspect addresses, fields and access
settings. The [examples](#worked-examples) pair each SVD declaration with its
generated C header.

## Device

| Element | Meaning | Default when absent |
|---|---|---|
| `<name>` | device name | `"device"` |
| `<vendor>`, `<series>`, `<version>`, `<description>` | metadata for the output banner | absent |
| `<licenseText>` | copied into the banner | absent |
| `<headerDefinitionsPrefix>` | prefix for emitted identifiers | none |
| `<addressUnitBits>` | bits per address step | `8` |
| `<width>` | data bus width in bits | `32` |
| `<size>`, `<access>`, `<resetValue>`, `<resetMask>` | device-level register defaults | absent |
| `<cpu>` | the processor description | absent |
| `<vendorExtensions>` | stored as text | absent |

## CPU

| Element | Meaning |
|---|---|
| `<name>`, `<revision>`, `<endian>` | core identity |
| `<mpuPresent>`, `<fpuPresent>`, `<vtorPresent>` | capability flags |
| `<nvicPrioBits>` | implemented priority bits |
| `<vendorSystickConfig>` | flag |
| `<deviceNumInterrupts>` | vector count, used to bounds-check the NVIC helpers |

## Peripheral

A peripheral starts at `baseAddress` (default `0`). Its `registers` element
contains registers and clusters.

| Element or attribute | Purpose |
|---|---|
| `name`, `description` | Instance name and description |
| `groupName`, `headerStructName` | [Family](../device/peripheral/families.md) and requested type name |
| `prependToName`, `appendToName` | [Affixes](../device/peripheral/naming.md#register-prefixes-and-suffixes) for every register, including those in clusters |
| `derivedFrom` | XML attribute naming a [base peripheral](../device/peripheral/derived.md) |
| `size`, `access`, `resetValue`, `resetMask` | [Defaults](../device/defaults.md) for registers |
| `addressBlock` | [Register, buffer or reserved region](../device/peripheral/address-blocks.md) |
| `interrupt` | [Interrupt name and vector number](../device/peripheral/interrupts.md) |
| `dim`, `dimIncrement`, `dimIndex` | [Repeated instances](#arrays) |

## Cluster

A [cluster](../device/peripheral/cluster/clusters.md) groups registers and
nested clusters at an `addressOffset` relative to its parent. Place each
`register` or `cluster` directly inside the cluster. A cluster can supply
register defaults and a `headerStructName`. Cluster inheritance produces a warning.

## Register

`addressOffset` is relative to the enclosing cluster or peripheral and defaults
to `0`. The [defaults](../device/defaults.md) supply missing `size`, `access`,
`resetValue` and `resetMask`. Use `fields` to describe individual bit ranges.

| Setting | Reference |
|---|---|
| `dataType` | [Storage width](../device/peripheral/register/data-types.md) |
| `readAction`, `modifiedWriteValues`, `writeConstraint`, `protection` | [Register and field access](../device/peripheral/register/side-effects.md) |
| `alternateRegister`, `alternateGroup` | [Alternate registers](#alternate-registers) |

## Derived registers

`<register derivedFrom="CH.CTRL">` copies missing properties and fields
from `CH.CTRL`. A field with the same name replaces the inherited field.
See [Inheritance](../device/peripheral/derived.md) for name lookup and overrides.

## Alternate registers

`alternateRegister` refers to another register at the same offset.
`alternateGroup` labels a mode. Registers called `DR` in different modes can
have different field layouts. See [Alternate views](../device/peripheral/alternates.md).

## Field

All three forms below select bits 4 through 7.

| Form | Example |
|---|---|
| `<bitRange>` | `[7:4]` |
| `<bitOffset>` + `<bitWidth>` | `4` and `4` |
| `<lsb>` + `<msb>` | `4` and `7` |

Use `enumeratedValues` to name values for `read`, `write` or `read-write`
(default). A value can be a number, a pattern such as `#01xx` or a fallback
with `isDefault=true`. See [Enumerated values](../device/peripheral/register/field/enum_set/enums.md).

## Arrays

| Element | Meaning |
|---|---|
| `dim` | Number of copies |
| `dimIncrement` | Spacing in address units, or bits for fields |
| `dimIndex` | Labels to substitute for `%s`, such as `A-D` or `0-3,7`. Defaults to consecutive numbers from zero. |
| `dimName` | Suggested name for the shared type |
| `dimArrayIndex` | Names for numeric indices, with an optional `headerEnumName` |

For `PWM%s` with `dim=2` and `dimIndex=A,B`, the instance names are
`PWMA` and `PWMB`. See [Arrays](../device/peripheral/arrays.md) for
indexed members and invalid declarations.

## Integers

| Written | Value |
|---|---|
| `42` | 42 |
| `0x1F` | 31 |
| `0b1010` | 10 |
| `#1010` | 10 |

## Booleans

`true` and `1` mean true. `false` and `0` mean false. Other values count as absent.

## Text

Leading and trailing whitespace is removed. Internal line breaks are preserved.

## Missing values

The [device table](#device) lists the defaults. A field requires a bit range.
A template containing `%s` requires `dim`.

## Unsupported elements

`alternateCluster`, `alternatePeripheral`, `headerSystemFilename` and
`sauRegionsConfig` have no effect on output. Regforge stores `vendorExtensions`
as text without interpreting the contents.

## Worked examples

### Naming precedence

[C output](../targets/c.md#naming-precedence)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <name>CAN_NODE0</name>
      <groupName>CAN</groupName>
      <headerStructName>CAN_NODE</headerStructName>
      <baseAddress>0x48014000</baseAddress>
      <registers>
        <register><name>NCR</name><addressOffset>0x0</addressOffset></register>
        <register><name>NSR</name><addressOffset>0x4</addressOffset></register>
      </registers>
    </peripheral>
  </peripherals>
</device>
```

</details>

### One group becoming two types

[C output](../targets/c.md#one-group-becoming-two-types)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <name>FPU_CPACR</name><groupName>FPU</groupName><baseAddress>0xE000ED88</baseAddress>
      <registers><register><name>CPACR</name><addressOffset>0x0</addressOffset></register></registers>
    </peripheral>
    <peripheral>
      <name>FPU</name><groupName>FPU</groupName><baseAddress>0xE000EF34</baseAddress>
      <registers>
        <register><name>FPCCR</name><addressOffset>0x0</addressOffset></register>
        <register><name>FPCAR</name><addressOffset>0x4</addressOffset></register>
      </registers>
    </peripheral>
  </peripherals>
</device>
```

</details>

### Two peripherals sharing one type

[C output](../targets/c.md#two-peripherals-sharing-one-type)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <name>UART0</name><groupName>UART</groupName><baseAddress>0x40004000</baseAddress>
      <registers>
        <register><name>DR</name><addressOffset>0x0</addressOffset></register>
        <register><name>SR</name><addressOffset>0x4</addressOffset><access>read-only</access></register>
      </registers>
    </peripheral>
    <peripheral derivedFrom="UART0">
      <name>UART1</name><baseAddress>0x40004400</baseAddress>
    </peripheral>
  </peripherals>
</device>
```

</details>

### A registers block and a buffer block

[C output](../targets/c.md#a-registers-block-and-a-buffer-block)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <name>UART0</name><baseAddress>0x40004000</baseAddress>
      <addressBlock><offset>0</offset><size>0x8</size><usage>registers</usage></addressBlock>
      <addressBlock><offset>0x8</offset><size>0x20</size><usage>buffer</usage></addressBlock>
      <registers>
        <register><name>DR</name><addressOffset>0x0</addressOffset></register>
        <register><name>SR</name><addressOffset>0x4</addressOffset><access>read-only</access></register>
      </registers>
    </peripheral>
  </peripherals>
</device>
```

</details>

### Inherited register properties

[C output](../targets/c.md#inherited-register-properties)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <name>MISC</name><baseAddress>0x40030000</baseAddress>
      <registers>
        <register><name>DR</name><addressOffset>0x0</addressOffset></register>
        <register><name>SR</name><addressOffset>0x4</addressOffset><access>read-only</access></register>
      </registers>
    </peripheral>
  </peripherals>
</device>
```

</details>

### A peripheral array with a register array

[C output](../targets/c.md#a-peripheral-array-with-a-register-array)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <dim>2</dim><dimIncrement>0x100</dimIncrement><dimIndex>A,B</dimIndex>
      <name>PWM%s</name><baseAddress>0x40015000</baseAddress>
      <addressBlock><offset>0</offset><size>0x30</size><usage>registers</usage></addressBlock>
      <registers>
        <register><name>CTRL</name><addressOffset>0x0</addressOffset></register>
        <register><dim>4</dim><dimIncrement>4</dimIncrement><name>CC[%s]</name><addressOffset>0x10</addressOffset></register>
        <register><dim>2</dim><dimIncrement>8</dimIncrement><name>DT%s</name><addressOffset>0x20</addressOffset></register>
      </registers>
    </peripheral>
  </peripherals>
</device>
```

</details>

### A cluster array

[C output](../targets/c.md#a-cluster-array)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <name>DMA</name><baseAddress>0x40016000</baseAddress>
      <addressBlock><offset>0</offset><size>0x50</size><usage>registers</usage></addressBlock>
      <registers>
        <register><name>CFG</name><addressOffset>0x0</addressOffset></register>
        <cluster>
          <dim>4</dim><dimIncrement>0x10</dimIncrement><name>CH[%s]</name><addressOffset>0x10</addressOffset>
          <register><name>CTRL</name><addressOffset>0x0</addressOffset></register>
          <register><name>SRC</name><addressOffset>0x4</addressOffset></register>
        </cluster>
      </registers>
    </peripheral>
  </peripherals>
</device>
```

</details>

### An alternate register pair

[C output](../targets/c.md#an-alternate-register-pair)

<details markdown="1">
<summary>Show SVD declaration</summary>

```xml
<?xml version="1.0" encoding="utf-8"?>
<device schemaVersion="1.3">
  <name>DEMO</name>
  <addressUnitBits>8</addressUnitBits>
  <width>32</width>
  <size>32</size>
  <access>read-write</access>
  <peripherals>
    <peripheral>
      <name>TIM1</name><baseAddress>0x40010000</baseAddress>
      <addressBlock><offset>0</offset><size>0x10</size><usage>registers</usage></addressBlock>
      <registers>
        <register><name>CR1</name><addressOffset>0x0</addressOffset></register>
        <register>
          <name>CCMR1_Output</name><addressOffset>0xC</addressOffset>
          <fields><field><name>OC1M</name><bitOffset>4</bitOffset><bitWidth>3</bitWidth></field></fields>
        </register>
        <register>
          <name>CCMR1_Input</name><alternateRegister>CCMR1_Output</alternateRegister><addressOffset>0xC</addressOffset>
          <fields><field><name>IC1F</name><bitOffset>4</bitOffset><bitWidth>4</bitWidth></field></fields>
        </register>
      </registers>
    </peripheral>
  </peripherals>
</device>
```

</details>
