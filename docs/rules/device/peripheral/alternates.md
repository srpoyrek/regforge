---
code:
  - regforge/ir/device/peripheral/alternate_set.py
  - regforge/ir/device/peripheral/registers_of.py
  - regforge/resolution/device/peripheral/alternate_set.py
  - regforge/layout/slots.py
  - regforge/validation/device/peripheral/alternate_set.py
  - regforge/naming/device/peripheral/alternate_set.py
  - regforge/writers/c/writer.py
tests:
  - tests/ir/device/peripheral/test_alternate_set.py
  - tests/ir/device/peripheral/test_registers_of.py
  - tests/resolution/device/peripheral/test_alternates.py
  - tests/resolution/device/peripheral/test_alternate_groups.py
  - tests/layout/test_slots.py
  - tests/validation/device/peripheral/test_alternate_set.py
  - tests/writers/c/test_alternates.py
---

# Alternate register views

Two registers can describe different uses of one hardware address.
For example, a timer can interpret the same bits differently for input
capture and output compare.

| Term | Purpose | Example |
|---|---|---|
| `alternateRegister` | Names the other register directly | `CCMR1_Input` names `CCMR1_Output` |
| `alternateGroup` | Labels a group and distinguishes repeated names | A second `DR` in group `Cal` becomes `DR_Cal` |
| `AlternateSet` | Holds the resolved views of one address | `DT0` and `DTR0` share offset `0x20` |

## Matching views

Regforge matches registers within the same peripheral or cluster.
The offset and array shape must agree. Views can differ in width, access,
fields or reset behavior. A shared group label alone does not link registers.

- `DTR%s` referring to `DT%s` pairs `DTR0` with `DT0` and `DTR1` with `DT1`.
- `CCI[%s]` referring to `CC[%s]` pairs two retained arrays of the same count and stride.
- A single register referring to a copy template selects its first copy with a warning.

## Repeated names

| Within one block | Result |
|---|---|
| Only one `DR`, in group `Cal` | The name stays `DR`. |
| Plain `DR` and grouped `DR` at the same offset | `DR` and `DR_Cal` become views. |
| The same pair at different offsets | Separate registers named `DR` and `DR_Cal` |
| A register or cluster already owns `DR_Cal` | The new view takes `DR_Cal_2`. |
| A cluster owns `P_DR_Cal_REG` and register affixes are `P_` and `_REG` | The new view takes `P_DR_Cal_2_REG`. |

If every duplicate has a group, the first declaration is primary.
[Generated names](output-names.md#one-register-name) reserve case variants within that block.

## Output and diagnostics

HTML links each view to the others. C uses a union as wide as the widest
view. `CCMR1_Input` and `CCMR1_Output` become `CCMR1.Input` and `CCMR1.Output`.
If the common prefix conflicts with another member, the union uses the primary
name and keeps full view names.

A missing target is an error. A self-reference, incompatible shape or different
offset produces a warning and leaves the registers unlinked. Conflicting reset
values also produce a warning. Unlinked overlaps can prevent C generation.

[Example SVD](../../formats/svd.md#an-alternate-register-pair) · [Generated C](../../targets/c.md#an-alternate-register-pair)

[CMSIS-SVD](../../formats/svd.md#alternate-registers) · [HTML reference](../../targets/html.md) · [C header](../../targets/c.md#union-members)
