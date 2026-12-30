# C header

```shell
regforge device.svd -o device.h
```

Include `device.h` to access registers by struct member or macro.
For example, `DC_DMA_CH_CTRL(1)` selects the control register of DMA channel 1
in the [DemoMCU reference](html.md).

## File order

The include guard and compiler checks precede the device constants, CPU
features, interrupt numbers, NVIC helpers and peripheral definitions.

## Type names

Peripherals with the same layout can share a struct. For example, `PWMA` and
`PWMB` share `dc_pwm_t`. See [Naming rules](../device/peripheral/naming.md)
for type selection and [C conventions](../device/peripheral/output-names.md)
for case, prefixes and suffixes.

## Instance names

An instance macro supplies a typed pointer at the peripheral base address.
`DC_PWMA->DT0` selects `DT0` in `PWMA`.

## Aliases

An instance can also have a type alias. For example,
`typedef dc_tim_t dc_tim2_t;` gives `TIM2` an instance-specific spelling.
The alias is omitted if the name is already in use.

## Layout constants

`_OFFSET` gives a member's byte offset. `_COUNT` and `_STRIDE` give the
element count and byte spacing. `_SIZE` describes a block's extent in bytes.

## Register members

### Type and qualifiers

| Width | Unsigned storage |
|---|---|
| 8 bits | `uint8_t` |
| 16 bits | `uint16_t` |
| 32 bits | `uint32_t` |
| 64 bits | `uint64_t` |

Register members are `volatile`. Read-only members also carry `const`.
C permits reads of write-only members. Observe the device's
[access restrictions](../device/peripheral/register/side-effects.md)
when using these members.

### Padding members

Reserved members fill gaps between addresses. Leave them untouched.

### Buffer windows

An [address block](../device/peripheral/address-blocks.md) with `usage=buffer`
becomes an array such as `BUFFER0`. Its count is in elements.

### Array members

`CC[%s]` with a four-byte stride and a 32-bit register becomes
`volatile uint32_t CC[DC_PWM_CC_COUNT]`. A wider stride requires
separate members with padding.

### Cluster members

A cluster becomes a nested struct. In `CH[1].CTRL`, the channel index
selects a cluster and `CTRL` selects a register inside it.

### Union members

[Alternate views](../device/peripheral/alternates.md) share one address
through a union. Select the member that matches the current hardware mode.

## Flat macros

`DC_PWMA_DT0` accesses the same register as `DC_PWMA->DT0`.

### Indexed macros

Supply one index for each array in the path, from the outermost array
inward. Indices start at zero.

## Field macros

```c
#define DC_GPIOA_MODER_MODE0_Pos (0U)
#define DC_GPIOA_MODER_MODE0_Msk (0x00000003UL)
#define DC_GPIOA_MODER_MODE0_INPUT (0U)
```

`_Pos` is the first bit. `_Msk` selects all bits in the field.
[Enumerated constants](../device/peripheral/register/field/enum_set/enums.md)
are unshifted. If `ON` means `0` on read and `1` on write, use
`_READ_ON` and `_WRITE_ON`. Patterns and catch-all entries have no C constant.

## Struct size

Compile-time assertions check byte width, member offsets, array strides and
declared sizes. C generation requires 8-bit address units and one of the
storage widths above. An unsupported layout stops generation with exit code `4`.

## Endianness and FPU

When compiler macros expose the target byte order and floating-point options,
the header checks them against the device's declared CPU features.

## MISRA C:2012

The project checks reference headers with the Cppcheck MISRA add-on.
Assess the generated header with the target compiler settings and project
deviation policy before making a compliance claim.

## Worked examples

### Naming precedence

[SVD input](../formats/svd.md#naming-precedence)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* CAN_NODE */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define CAN_NODE_NCR_OFFSET (0x00000000UL)
#define CAN_NODE_NSR_OFFSET (0x00000004UL)

typedef struct {
    volatile uint32_t NCR;  /* 0x00 */
    volatile uint32_t NSR;  /* 0x04 */
} can_node_t;
REGFORGE_STATIC_ASSERT(offsetof(can_node_t, NCR) == CAN_NODE_NCR_OFFSET, CAN_NODE_NCR_OFFSET_CHECK, "CAN_NODE.NCR offset");
REGFORGE_STATIC_ASSERT(offsetof(can_node_t, NSR) == CAN_NODE_NSR_OFFSET, CAN_NODE_NSR_OFFSET_CHECK, "CAN_NODE.NSR offset");

/* Per-instance names for the shared type, so a signature never has to know
 * which instances share a layout. Aliases, not distinct types: a function
 * taking can_node_t * accepts any of them. */
typedef can_node_t can_node0_t;

/* CAN_NODE0 @ 0x48014000 */
#define CAN_NODE0_BASE (0x48014000UL)
#define CAN_NODE0 ((can_node_t *)(uintptr_t)CAN_NODE0_BASE)

/* CAN_NODE0.NCR */
#define CAN_NODE0_NCR (CAN_NODE0->NCR)

/* CAN_NODE0.NSR */
#define CAN_NODE0_NSR (CAN_NODE0->NSR)
```

</details>

### One group becoming two types

[SVD input](../formats/svd.md#one-group-becoming-two-types)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* FPU_CPACR */
/* family FPU: split 2 ways by layout (FPU_CPACR | FPU); FPU_CPACR first differs from FPU at CPACR */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define FPU_CPACR_CPACR_OFFSET (0x00000000UL)

typedef struct {
    volatile uint32_t CPACR;  /* 0x00 */
} fpu_cpacr_t;
REGFORGE_STATIC_ASSERT(offsetof(fpu_cpacr_t, CPACR) == FPU_CPACR_CPACR_OFFSET, FPU_CPACR_CPACR_OFFSET_CHECK, "FPU_CPACR.CPACR offset");

/* FPU_CPACR @ 0xE000ED88 */
#define FPU_CPACR_BASE (0xE000ED88UL)
#define FPU_CPACR ((fpu_cpacr_t *)(uintptr_t)FPU_CPACR_BASE)

/* FPU_CPACR.CPACR */
#define FPU_CPACR_CPACR (FPU_CPACR->CPACR)


/* -------------------------------------------------------------------------- */
/* FPU */
/* family FPU: split 2 ways by layout (FPU_CPACR | FPU); first differs at CPACR */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define FPU_FPCCR_OFFSET (0x00000000UL)
#define FPU_FPCAR_OFFSET (0x00000004UL)

typedef struct {
    volatile uint32_t FPCCR;  /* 0x00 */
    volatile uint32_t FPCAR;  /* 0x04 */
} fpu_t;
REGFORGE_STATIC_ASSERT(offsetof(fpu_t, FPCCR) == FPU_FPCCR_OFFSET, FPU_FPCCR_OFFSET_CHECK, "FPU.FPCCR offset");
REGFORGE_STATIC_ASSERT(offsetof(fpu_t, FPCAR) == FPU_FPCAR_OFFSET, FPU_FPCAR_OFFSET_CHECK, "FPU.FPCAR offset");

/* FPU @ 0xE000EF34 */
#define FPU_BASE (0xE000EF34UL)
#define FPU ((fpu_t *)(uintptr_t)FPU_BASE)

/* FPU.FPCCR */
#define FPU_FPCCR (FPU->FPCCR)

/* FPU.FPCAR */
#define FPU_FPCAR (FPU->FPCAR)
```

</details>

### Two peripherals sharing one type

[SVD input](../formats/svd.md#two-peripherals-sharing-one-type)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* UART (family: UART0, UART1) */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define UART_DR_OFFSET (0x00000000UL)
#define UART_SR_OFFSET (0x00000004UL)

typedef struct {
    volatile uint32_t       DR;  /* 0x00 */
    volatile const uint32_t SR;  /* 0x04 */
} uart_t;
REGFORGE_STATIC_ASSERT(offsetof(uart_t, DR) == UART_DR_OFFSET, UART_DR_OFFSET_CHECK, "UART.DR offset");
REGFORGE_STATIC_ASSERT(offsetof(uart_t, SR) == UART_SR_OFFSET, UART_SR_OFFSET_CHECK, "UART.SR offset");

/* Per-instance names for the shared type, so a signature never has to know
 * which instances share a layout. Aliases, not distinct types: a function
 * taking uart_t * accepts any of them. */
typedef uart_t uart0_t;
typedef uart_t uart1_t;

/* UART0 @ 0x40004000 */
#define UART0_BASE (0x40004000UL)
#define UART0 ((uart_t *)(uintptr_t)UART0_BASE)

/* UART0.DR */
#define UART0_DR (UART0->DR)

/* UART0.SR */
#define UART0_SR (UART0->SR)

/* UART1 @ 0x40004400 */
#define UART1_BASE (0x40004400UL)
#define UART1 ((uart_t *)(uintptr_t)UART1_BASE)

/* UART1.DR */
#define UART1_DR (UART1->DR)

/* UART1.SR */
#define UART1_SR (UART1->SR)
```

</details>

### A registers block and a buffer block

[SVD input](../formats/svd.md#a-registers-block-and-a-buffer-block)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* UART0 */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define UART0_DR_OFFSET      (0x00000000UL)
#define UART0_SR_OFFSET      (0x00000004UL)
#define UART0_BUFFER0_OFFSET (0x00000008UL)
#define UART0_BUFFER0_COUNT  (8U)
#define UART0_SIZE           (0x00000028UL)

typedef struct {
    volatile uint32_t       DR;                            /* 0x00 */
    volatile const uint32_t SR;                            /* 0x04 */
    volatile uint32_t       BUFFER0[UART0_BUFFER0_COUNT];  /* 0x08  (buffer) */
} uart0_t;
REGFORGE_STATIC_ASSERT(offsetof(uart0_t, DR) == UART0_DR_OFFSET, UART0_DR_OFFSET_CHECK, "UART0.DR offset");
REGFORGE_STATIC_ASSERT(offsetof(uart0_t, SR) == UART0_SR_OFFSET, UART0_SR_OFFSET_CHECK, "UART0.SR offset");
REGFORGE_STATIC_ASSERT(offsetof(uart0_t, BUFFER0) == UART0_BUFFER0_OFFSET, UART0_BUFFER0_OFFSET_CHECK, "UART0.BUFFER0 offset");
REGFORGE_STATIC_ASSERT(sizeof(uart0_t) == UART0_SIZE, UART0_SIZE_CHECK, "UART0 struct size vs addressBlock");

/* UART0 @ 0x40004000 */
#define UART0_BASE (0x40004000UL)
#define UART0 ((uart0_t *)(uintptr_t)UART0_BASE)

/* UART0.DR */
#define UART0_DR (UART0->DR)

/* UART0.SR */
#define UART0_SR (UART0->SR)
```

</details>

### Inherited register properties

[SVD input](../formats/svd.md#inherited-register-properties)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* MISC */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define MISC_DR_OFFSET (0x00000000UL)
#define MISC_SR_OFFSET (0x00000004UL)

typedef struct {
    volatile uint32_t       DR;  /* 0x00 */
    volatile const uint32_t SR;  /* 0x04 */
} misc_t;
REGFORGE_STATIC_ASSERT(offsetof(misc_t, DR) == MISC_DR_OFFSET, MISC_DR_OFFSET_CHECK, "MISC.DR offset");
REGFORGE_STATIC_ASSERT(offsetof(misc_t, SR) == MISC_SR_OFFSET, MISC_SR_OFFSET_CHECK, "MISC.SR offset");

/* MISC @ 0x40030000 */
#define MISC_BASE (0x40030000UL)
#define MISC ((misc_t *)(uintptr_t)MISC_BASE)

/* MISC.DR */
#define MISC_DR (MISC->DR)

/* MISC.SR */
#define MISC_SR (MISC->SR)
```

</details>

### A peripheral array with a register array

[SVD input](../formats/svd.md#a-peripheral-array-with-a-register-array)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* PWM (family: PWMA, PWMB) */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define PWM_CTRL_OFFSET    (0x00000000UL)
#define PWM_RESERVED0_SIZE (0x0000000CUL)
#define PWM_CC_OFFSET      (0x00000010UL)
#define PWM_CC_STRIDE      (0x00000004UL)
#define PWM_CC_COUNT       (4U)
#define PWM_DT0_OFFSET     (0x00000020UL)
#define PWM_RESERVED1_SIZE (0x00000004UL)
#define PWM_DT1_OFFSET     (0x00000028UL)
#define PWM_RESERVED2_SIZE (0x00000004UL)
#define PWM_SIZE           (0x00000030UL)

typedef struct {
    volatile uint32_t CTRL;                           /* 0x00 */
    uint8_t           RESERVED0[PWM_RESERVED0_SIZE];  /* 0x04  (reserved) */
    volatile uint32_t CC[PWM_CC_COUNT];               /* 0x10 */
    volatile uint32_t DT0;                            /* 0x20 */
    uint8_t           RESERVED1[PWM_RESERVED1_SIZE];  /* 0x24  (reserved) */
    volatile uint32_t DT1;                            /* 0x28 */
    uint8_t           RESERVED2[PWM_RESERVED2_SIZE];  /* 0x2C  (reserved) */
} pwm_t;
REGFORGE_STATIC_ASSERT(offsetof(pwm_t, CTRL) == PWM_CTRL_OFFSET, PWM_CTRL_OFFSET_CHECK, "PWM.CTRL offset");
REGFORGE_STATIC_ASSERT(offsetof(pwm_t, CC) == PWM_CC_OFFSET, PWM_CC_OFFSET_CHECK, "PWM.CC offset");
REGFORGE_STATIC_ASSERT(offsetof(pwm_t, DT0) == PWM_DT0_OFFSET, PWM_DT0_OFFSET_CHECK, "PWM.DT0 offset");
REGFORGE_STATIC_ASSERT(offsetof(pwm_t, DT1) == PWM_DT1_OFFSET, PWM_DT1_OFFSET_CHECK, "PWM.DT1 offset");
REGFORGE_STATIC_ASSERT(sizeof(((pwm_t *)0)->CC[0]) == PWM_CC_STRIDE, PWM_CC_STRIDE_CHECK, "PWM.CC element size vs dimIncrement");
REGFORGE_STATIC_ASSERT(sizeof(pwm_t) == PWM_SIZE, PWM_SIZE_CHECK, "PWM struct size vs addressBlock");

/* Per-instance names for the shared type, so a signature never has to know
 * which instances share a layout. Aliases, not distinct types: a function
 * taking pwm_t * accepts any of them. */
typedef pwm_t pwma_t;
typedef pwm_t pwmb_t;

/* PWMA @ 0x40015000 */
#define PWMA_BASE (0x40015000UL)
#define PWMA ((pwm_t *)(uintptr_t)PWMA_BASE)

/* PWMA.CTRL */
#define PWMA_CTRL (PWMA->CTRL)

/* PWMA.CC[4] */
#define PWMA_CC_COUNT PWM_CC_COUNT
#define PWMA_CC(cc_index) (PWMA->CC[(cc_index)])

/* PWMA.DT0 */
#define PWMA_DT0 (PWMA->DT0)

/* PWMA.DT1 */
#define PWMA_DT1 (PWMA->DT1)

/* PWMB @ 0x40015100 */
#define PWMB_BASE (0x40015100UL)
#define PWMB ((pwm_t *)(uintptr_t)PWMB_BASE)

/* PWMB.CTRL */
#define PWMB_CTRL (PWMB->CTRL)

/* PWMB.CC[4] */
#define PWMB_CC_COUNT PWM_CC_COUNT
#define PWMB_CC(cc_index) (PWMB->CC[(cc_index)])

/* PWMB.DT0 */
#define PWMB_DT0 (PWMB->DT0)

/* PWMB.DT1 */
#define PWMB_DT1 (PWMB->DT1)
```

</details>

### A cluster array

[SVD input](../formats/svd.md#a-cluster-array)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* DMA */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define DMA_CFG_OFFSET        (0x00000000UL)
#define DMA_RESERVED0_SIZE    (0x0000000CUL)
#define DMA_CH_OFFSET         (0x00000010UL)
#define DMA_CH_STRIDE         (0x00000010UL)
#define DMA_CH_COUNT          (4U)
#define DMA_CH_CTRL_OFFSET    (0x00000000UL)
#define DMA_CH_SRC_OFFSET     (0x00000004UL)
#define DMA_CH_RESERVED0_SIZE (0x00000008UL)
#define DMA_SIZE              (0x00000050UL)

/* DMA.CH (4 elements, 0x10 bytes apart) */
typedef struct {
    volatile uint32_t CTRL;                              /* 0x00 */
    volatile uint32_t SRC;                               /* 0x04 */
    uint8_t           RESERVED0[DMA_CH_RESERVED0_SIZE];  /* 0x08  (reserved) */
} dma_ch_t;
REGFORGE_STATIC_ASSERT(offsetof(dma_ch_t, CTRL) == DMA_CH_CTRL_OFFSET, DMA_CH_CTRL_OFFSET_CHECK, "DMA.CH.CTRL offset");
REGFORGE_STATIC_ASSERT(offsetof(dma_ch_t, SRC) == DMA_CH_SRC_OFFSET, DMA_CH_SRC_OFFSET_CHECK, "DMA.CH.SRC offset");
REGFORGE_STATIC_ASSERT(sizeof(dma_ch_t) == DMA_CH_STRIDE, DMA_CH_STRIDE_CHECK, "DMA.CH element size vs dimIncrement");

typedef struct {
    volatile uint32_t CFG;                            /* 0x00 */
    uint8_t           RESERVED0[DMA_RESERVED0_SIZE];  /* 0x04  (reserved) */
    dma_ch_t          CH[DMA_CH_COUNT];               /* 0x10 */
} dma_t;
REGFORGE_STATIC_ASSERT(offsetof(dma_t, CFG) == DMA_CFG_OFFSET, DMA_CFG_OFFSET_CHECK, "DMA.CFG offset");
REGFORGE_STATIC_ASSERT(offsetof(dma_t, CH) == DMA_CH_OFFSET, DMA_CH_OFFSET_CHECK, "DMA.CH offset");
REGFORGE_STATIC_ASSERT(sizeof(dma_t) == DMA_SIZE, DMA_SIZE_CHECK, "DMA struct size vs addressBlock");

/* DMA @ 0x40016000 */
#define DMA_BASE (0x40016000UL)
#define DMA ((dma_t *)(uintptr_t)DMA_BASE)

/* DMA.CFG */
#define DMA_CFG (DMA->CFG)

/* DMA.CH[4].CTRL */
#define DMA_CH_CTRL(ch_index) (DMA->CH[(ch_index)].CTRL)

/* DMA.CH[4].SRC */
#define DMA_CH_SRC(ch_index) (DMA->CH[(ch_index)].SRC)
```

</details>

### An alternate register pair

[SVD input](../formats/svd.md#an-alternate-register-pair)

<details markdown="1">
<summary>Show C excerpt</summary>

```c
/* Peripherals */

/* -------------------------------------------------------------------------- */
/* TIM1 */

/* Layout constants: byte offsets from an instance's base; a cluster's members
 * are relative to one element of that cluster. Every assert below refers to
 * these, so each number is written once; the register macros go through the
 * typed instance and repeat none of them. */
#define TIM1_CR1_OFFSET     (0x00000000UL)
#define TIM1_RESERVED0_SIZE (0x00000008UL)
#define TIM1_CCMR1_OFFSET   (0x0000000CUL)
#define TIM1_CCMR1_SIZE     (0x00000004UL)
#define TIM1_SIZE           (0x00000010UL)

typedef struct {
    volatile uint32_t CR1;                             /* 0x00 */
    uint8_t           RESERVED0[TIM1_RESERVED0_SIZE];  /* 0x04  (reserved) */
    union {
        volatile uint32_t Output;  /* 0x0C */
        volatile uint32_t Input;   /* 0x0C */
    } CCMR1;  /* 0x0C  one register, 2 views */
} tim1_t;
REGFORGE_STATIC_ASSERT(offsetof(tim1_t, CR1) == TIM1_CR1_OFFSET, TIM1_CR1_OFFSET_CHECK, "TIM1.CR1 offset");
REGFORGE_STATIC_ASSERT(offsetof(tim1_t, CCMR1) == TIM1_CCMR1_OFFSET, TIM1_CCMR1_OFFSET_CHECK, "TIM1.CCMR1 offset");
REGFORGE_STATIC_ASSERT(sizeof(((tim1_t *)0)->CCMR1) == TIM1_CCMR1_SIZE, TIM1_CCMR1_SIZE_CHECK, "TIM1.CCMR1 union size");
REGFORGE_STATIC_ASSERT(sizeof(tim1_t) == TIM1_SIZE, TIM1_SIZE_CHECK, "TIM1 struct size vs addressBlock");

/* TIM1 @ 0x40010000 */
#define TIM1_BASE (0x40010000UL)
#define TIM1 ((tim1_t *)(uintptr_t)TIM1_BASE)

/* TIM1.CR1 */
#define TIM1_CR1 (TIM1->CR1)

/* TIM1.CCMR1_Output  [alternate: CCMR1_Input] */
#define TIM1_CCMR1_OUTPUT (TIM1->CCMR1.Output)
#define TIM1_CCMR1_OUTPUT_OC1M_Pos (4U)
#define TIM1_CCMR1_OUTPUT_OC1M_Msk (0x00000070UL)

/* TIM1.CCMR1_Input  [alternate: CCMR1_Output] */
#define TIM1_CCMR1_INPUT (TIM1->CCMR1.Input)
#define TIM1_CCMR1_INPUT_IC1F_Pos (4U)
#define TIM1_CCMR1_INPUT_IC1F_Msk (0x000000F0UL)
```

</details>
