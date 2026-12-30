---
code:
  - regforge/traversal/block.py
  - regforge/traversal/register.py
  - regforge/ir/device/peripheral/cluster/cluster.py
  - regforge/layout/block.py
  - regforge/writers/c/writer.py
  - regforge/writers/c/naming.py
  - regforge/geometry/device/peripheral/cluster/cluster.py
tests:
  - tests/traversal/test_block.py
  - tests/traversal/test_register.py
  - tests/writers/c/test_width.py
  - tests/readers/svd/whole_file/test_clusters.py
  - tests/layout/test_block.py
  - tests/writers/c/test_clusters.py
  - tests/geometry/device/peripheral/cluster/test_cluster.py
---

# Clusters

A cluster groups registers and nested clusters under a common offset. A
single cluster can represent one DMA channel. Adding `dim` repeats that group.

## Example

`DMA.CH.CTRL` names the control register inside the channel cluster.
With `CH` at offset `0x20` and `CTRL` at `0x04` inside it, the register offset
is `0x24`. A channel stride of `0x10` places the next control register at `0x34`.

| Declaration | Result |
|---|---|
| `CH` | One register group |
| `CH%s` with two copies | Two named groups, `CH0` and `CH1` |
| `CH[%s]` with two copies | One indexed group, `CH[0]` and `CH[1]` |

## Layout and validation

The C header uses a nested struct. A stride larger than the contents adds
padding. A smaller stride overlaps the next channel and prevents C output.
Diagnostics include every enclosing cluster in the path.

A cluster can override [register defaults](../../defaults.md). Its
[type name](../naming.md#type-names) can differ from its member name.

[Example SVD](../../../formats/svd.md#a-cluster-array) · [Generated C](../../../targets/c.md#a-cluster-array)

[CMSIS-SVD](../../../formats/svd.md#cluster) · [HTML reference](../../../targets/html.md) · [C header](../../../targets/c.md#cluster-members)
