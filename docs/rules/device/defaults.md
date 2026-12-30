---
code:
  - regforge/resolution/device/device.py
tests:
  - tests/resolution/device/test_device_resolution.py
---

# Register defaults

Each property uses the closest declaration. A register can inherit its size
from the device and its access from the peripheral.

## Inheritance order

| Priority | Source |
|---|---|
| 1 | Register, including properties inherited through [`derivedFrom`](peripheral/derived.md) |
| 2 | Innermost cluster, then enclosing clusters |
| 3 | Peripheral |
| 4 | Device |

This order applies separately to `size`, `access`, `resetValue` and `resetMask`.
A field inherits access and write constraints from its register unless it
provides an override.

## Example

A device sets `size=32` and `access=read-write`. The `UART` peripheral sets
`access=read-only`. Its `STATUS` register inherits a 32-bit width and read-only
access. A register that explicitly sets `size=16` keeps the same access.

## Missing values

- With no access declaration, Regforge uses `read-write` and issues a warning.
- A missing register width prevents C generation.
- A missing reset value appears as unknown in HTML. A reset mask identifies
  which bits have defined values. C omits a mask that covers every bit.

[Example SVD](../formats/svd.md#inherited-register-properties) · [Generated C](../targets/c.md#inherited-register-properties)

[CMSIS-SVD](../formats/svd.md#device) · [HTML reference](../targets/html.md) · [C header](../targets/c.md#register-members)
