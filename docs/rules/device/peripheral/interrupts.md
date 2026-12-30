---
code:
  - regforge/interrupts.py
  - regforge/arch.py
  - regforge/resolve.py
  - regforge/resolution/device/peripheral/interrupt.py
  - regforge/naming/device/peripheral/interrupt.py
tests:
  - tests/core/test_interrupts.py
  - tests/resolution/device/peripheral/test_interrupt_resolution.py
  - tests/naming/device/peripheral/test_interrupt.py
  - tests/check/test_derived_interrupts.py
  - tests/writers/c/test_interrupts.py
---

# Interrupts

An interrupt associates a name with a vector number. `UART0` can use
vector 20 while `UART1` uses vector 21, even when both share a register layout.

## Inheritance and repetition

| Declaration | Result |
|---|---|
| `UART1` derives from `UART0` | Each peripheral supplies its own interrupts. A missing vector or a repeated base vector produces a warning. |
| `UART%s` with labels `A,B` and interrupt `UART%s_IRQ` | `UARTA_IRQ` and `UARTB_IRQ` retain the declared vector number. |
| The same template with a fixed interrupt `WAKE` | Only `UARTA` receives `WAKE`. A warning identifies the other copies. |

## Generated output

HTML lists interrupt names and numbers per peripheral. C emits a device-wide
interrupt enum in vector order. A shared vector has one enum entry and a
comment identifying the peripherals that share it.

NVIC helpers require a recognized Cortex-M controller and declared interrupts.
Priority helpers use the processor's `nvicPrioBits` setting.

[CMSIS-SVD](../../formats/svd.md#peripheral) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md#file-order)
