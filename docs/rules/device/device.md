---
code:
  - regforge/readers/svd/device/device.py
  - regforge/naming/device/cpu.py
  - regforge/architecture/controller.py
  - regforge/writers/html/device/cpu.py
tests:
  - tests/naming/device/test_device.py
  - tests/naming/device/test_cpu.py
  - tests/writers/html/device/test_cpu_html.py
  - tests/writers/c/test_cpu.py
---

# Device and CPU

The **device** describes the whole chip. The **CPU** describes the processor
inside it. DemoMCU is the chip name and `CM0PLUS` is its core.

| [SVD input](../formats/svd.md#device) | What regforge does | Example |
|---|---|---|
| `name` | Names the device. A missing name falls back to `device`. | `DemoMCU` |
| `addressUnitBits` | Sets the size of one address step. The default is 8 bits. | Offset `4` means four bytes on an 8-bit address unit. |
| `width` | Sets the bus width. The default is 32 bits. | A wider register may need several transfers. |
| `headerDefinitionsPrefix` | Supplies the prefix for C hardware identifiers. | `DC_` gives `DC_PWMA`. |

## Processor facts

The [CPU declaration](../formats/svd.md#cpu) can supply a core, revision, byte
order, MPU, FPU, VTOR, priority bits and interrupt count. The
[HTML reference](../targets/html.md) lists the stated facts. The [C header](../targets/c.md)
uses `#define DEMOMCU_CPU_CORE "CM0PLUS"` for this example.

Core lookup ignores case and surrounding spaces. An unknown core supplies no
controller-specific helpers. The source name remains available for display.

See [address math](address-math.md), [register defaults](defaults.md) and
[interrupts](peripheral/interrupts.md) for how those settings apply to peripherals.

[CMSIS-SVD](../formats/svd.md#device) · [HTML reference](../targets/html.md) · [C header](../targets/c.md)
