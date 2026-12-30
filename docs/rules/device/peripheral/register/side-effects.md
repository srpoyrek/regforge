---
code:
  - regforge/ir/device/peripheral/register/access_behavior.py
  - regforge/resolution/device/peripheral/register/register.py
  - regforge/resolution/device/peripheral/register/access_behavior.py
  - regforge/resolution/device/peripheral/register/write_constraint.py
  - regforge/resolution/device/peripheral/register/modified_write_values.py
  - regforge/resolution/device/peripheral/register/read_action.py
  - regforge/resolution/device/peripheral/register/field/field.py
  - regforge/resolution/collector.py
  - regforge/ir/device/peripheral/register/modified_write_values.py
  - regforge/ir/device/peripheral/register/read_action.py
  - regforge/ir/device/access.py
tests:
  - tests/ir/device/peripheral/register/test_access_behavior.py
  - tests/resolution/device/peripheral/register/test_register_resolution.py
  - tests/resolution/device/peripheral/register/test_access_behavior_resolution.py
  - tests/resolution/device/peripheral/register/test_write_constraint_resolution.py
  - tests/resolution/device/peripheral/register/test_modified_write_values_resolution.py
  - tests/resolution/device/peripheral/register/test_read_action_resolution.py
  - tests/resolution/device/peripheral/register/field/test_field_resolution.py
  - tests/resolution/test_collector.py
---

# Register and field access

A timer sets `DONE` to `1` when it finishes. How software clears that flag
depends on the register definition.

| CPU operation | Clear on read | Write one to clear |
|---|---|---|
| Timer finishes | `DONE = 1` | `DONE = 1` |
| Read `DONE` | Returns `1` and clears the flag | Returns `1` and leaves the flag set |
| Read again, before another event | Returns `0` | Returns `1` |
| Acknowledge the event | The first read already did this | Write `1` to `DONE`. The flag becomes `0`. |

A **side effect** is a change the hardware makes during an access. Even a
debugger reading a clear-on-read flag can consume the event.

## Read behavior

`readAction` describes what happens when software reads the register or field.

| Value | Effect of a read |
|---|---|
| `clear` | Clears the selected bits |
| `set` | Sets the selected bits |
| `modify` | Changes the value in a device-specific way |
| `modifyExternal` | Changes another part of the device, such as advancing a FIFO |

## Write behavior

`modifiedWriteValues` describes how hardware interprets the written bits.

| Value | Write `0` | Write `1` |
|---|---|---|
| `oneToClear` | Unchanged | Clear |
| `oneToSet` | Unchanged | Set |
| `oneToToggle` | Unchanged | Toggle |
| `zeroToClear` | Clear | Unchanged |
| `zeroToSet` | Set | Unchanged |
| `zeroToToggle` | Toggle | Unchanged |
| `clear` | Clear | Clear |
| `set` | Set | Set |

`modify` leaves the result to the device. For a register containing only
write-one-to-clear flags, write the mask of the flags to clear. Reading the
register and writing its value back can clear other pending flags.

## Write constraints

`writeConstraint` limits the values software may write. A field inherits its
register's constraint unless the field declares its own.

| Form | Requirement |
|---|---|
| `range` | Inclusive minimum and maximum must fit the register or field. |
| `writeAsRead=true` | Write back the last value read. The actual value is known only at runtime. |
| `useEnumeratedValues=true` | Use an explicit number or pattern in the write set, falling back to the read-write set. A catch-all alone is insufficient. |

A two-bit `MODE` field accepts values `0` through `3`. An upper bound of `4`
produces this diagnostic.

```text
P.CTRL.MODE: writeConstraint range 0..4 does not fit in 2 bits
```

## Protection

[Access](../../access.md) controls which operations are allowed. `protection`
specifies the permission needed to reach the register. `s` requires secure
access, `p` requires privileged access, and `n` allows non-secure access.
The HTML page shows protection declared directly on the register.

## Diagnostics

| Condition | Result |
|---|---|
| Write behavior or a write restriction on a read-only element | Warning |
| Read action on a write-only element, including `writeOnce` | Warning |
| `writeAsRead` without read access, or required write values missing | Warning |
| Empty or mixed constraints, missing bounds, reversed range or out-of-range bound | Error |

The terminal lists findings. HTML describes the declared behavior. The C
header provides register access without enforcing write constraints.

[CMSIS-SVD](../../../formats/svd.md#register) · [HTML reference](../../../targets/html.md) · [C header](../../../targets/c.md#field-macros)
