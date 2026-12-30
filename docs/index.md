# regforge

Converts a register description in one format into source code or documentation.
Today that is CMSIS-SVD in, and a C header or an HTML register reference out.

## Where to start

- **[Rules](rules/README.md)** — every decision regforge makes about the
  output, with input, output, and corner cases for each.
- **[CMSIS-SVD](rules/formats/svd.md)** — what is read from the file, and what
  is not.
- **[HTML register reference](rules/targets/html.md)** — explore the generated
  DemoMCU reference in your browser and download its SVD.
- **[C header](rules/targets/c.md)** — see the generated types and macros.

## Install and run

```
pip install regforge
regforge device.svd -o device.h        # C header
regforge device.svd -o device.html     # HTML register reference
```

The full command reference and compiler support table are in the
[project README](https://github.com/srpoyrek/regforge#readme).
