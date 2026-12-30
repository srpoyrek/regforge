# regforge rules

regforge reads [CMSIS-SVD](formats/svd.md) into a shared device model. The
[HTML register reference](targets/html.md) and the [C header](targets/c.md)
share the same resolved names, addresses and fields. Validation runs before
either writer produces output.

```
    input format          rules            output target
  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
  │ formats/svd  │──►│  naming      │──►│ targets/html │
  │              │   │  families    │   │ targets/c    │
  └──────────────┘   │  ...         │   └──────────────┘
                     └──────────────┘
```

## Rules

A rule page sits in the folder of the highest element it is about, the folder that element's
class sits in under `regforge/ir/`, so the folders here are the folders of the code: a device
holds peripherals, a peripheral holds clusters and registers, a register holds fields, and a
field holds enumerated sets. The SVD reader, the resolution classes and the HTML writer, and
their tests, are laid out in the same folders.

| Element | Rule | Decides |
|---|---|---|
| Device | [structure.md](device/structure.md) | The order of blocks in a generated file |
| | [defaults.md](device/defaults.md) | Inherited size, access, reset settings and field write constraints |
| | [address-math.md](device/address-math.md) | Address units, bus width, member offsets |
| | [access.md](device/access.md) | A field's access beyond its register's, a set beside an access that forbids it, how a misspelt value is read |
| Peripheral | [naming.md](device/peripheral/naming.md) | Register prefixes and suffixes, type names |
| | [families.md](device/peripheral/families.md) | Which peripherals share one type |
| | [address-blocks.md](device/peripheral/address-blocks.md) | Declared footprint, size contract, padding |
| | [interrupts.md](device/peripheral/interrupts.md) | Vectors, and what `derivedFrom` does not carry |
| | [arrays.md](device/peripheral/arrays.md) | Repetition with `Dim`, the origin of each copy and how to group copies |
| | [derived.md](device/peripheral/derived.md) | A register or an enumerated set that is another one: what `derivedFrom` copies |
| | [alternates.md](device/peripheral/alternates.md) | How `alternateRegister` and `alternateGroup` determine the views in an `AlternateSet` |
| Cluster | [clusters.md](device/peripheral/cluster/clusters.md) | Register blocks, nesting and repeated channels |
| Register | [bits.md](device/peripheral/register/bits.md) | Which field owns a bit, and two claimants on one bit |
| | [data-types.md](device/peripheral/register/data-types.md) | A data type of another width than its register |
| | [side-effects.md](device/peripheral/register/side-effects.md) | Write constraints, access checks on read and write actions, and protection |
| Field | [fields.md](device/peripheral/register/field/fields.md) | A field past the register's width, two fields on one bit, two fields with one name |
| Enumerated set | [enums.md](device/peripheral/register/field/enum_set/enums.md) | An entry the field cannot hold, two entries on one number, a repeated name, two sets of one direction |

## Input formats

| Format | Page |
|---|---|
| CMSIS-SVD | [formats/svd.md](formats/svd.md) |

## Output targets

| Target | Page |
|---|---|
| HTML | [Browse the DemoMCU register reference](targets/html.md) |
| C | [targets/c.md](targets/c.md) |

## Findings

A check reports either a warning or an error. Checks belong to the rules, not to
a format or a target: they read the model, so they run whatever the pair is.

| Severity | Used for |
|---|---|
| `WARNING` | The source may be wrong, or regforge cannot verify it |
| `ERROR` | The source contradicts itself; no hardware could match it |

Example of each:

- `WARNING`: a register is wider than the bus. This can be a multi-access
  register or a mistake, so a person decides.
- `ERROR`: the bus is narrower than one address unit. This cannot be built.

Checks live in `regforge/check.py`. Adding a function to the `ALL_CHECKS` tuple
is all the wiring needed; the CLI picks it up from there.
