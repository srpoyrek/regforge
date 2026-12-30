# regforge

Generate a register reference or a C header from a [CMSIS-SVD file](rules/formats/svd.md).

[Open the DemoMCU reference](rules/targets/html.md) to explore a real output file.
The [C header](rules/targets/c.md) shows the same registers as types and macros.

## Where to start

| Section | Find an answer |
|---|---|
| [Naming rules](rules/device/peripheral/naming.md) | How does `PWM%s` become `PWMA` and `PWMB`? |
| [Subsystems](rules/README.md#subsystems) | Where does `CTRL` sit inside a DMA channel? |
| [Concepts](rules/README.md#concepts) | How do copies, alternate views and inheritance differ? |

The [register map guide](rules/README.md) links each topic to its examples and checks.

## Install and run

```
pip install regforge
regforge device.svd -o device.h        # C header
regforge device.svd -o device.html     # HTML register reference
```

The full command reference and compiler support table are in the
[project README](https://github.com/srpoyrek/regforge#readme).
