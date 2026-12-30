# Regforge

Generate a standalone HTML register reference or a C header from a
[CMSIS-SVD file](rules/formats/svd.md).

## Quick start

From the repository root, install Regforge and pass the path to an SVD file.

```shell
python -m pip install .
regforge device.svd -o device.html
regforge device.svd -o device.h
```

The output extension selects the format. Validation messages appear in
the terminal. The [DemoMCU example](rules/targets/html.md) includes a
working HTML reference and the source SVD.

## Reference

| Task | Page |
|---|---|
| Locate a peripheral, register or field | [Register map](rules/README.md#subsystems) |
| Interpret a generated identifier | [Naming rules](rules/device/peripheral/naming.md) |
| Compare arrays, alternate views and inheritance | [Concepts](rules/README.md#concepts) |
| Check how a read or write changes a flag | [Register and field access](rules/device/peripheral/register/side-effects.md) |
| Use generated types and macros | [C header](rules/targets/c.md) |
