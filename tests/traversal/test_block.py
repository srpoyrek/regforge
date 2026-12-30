"""Cluster chains and accumulated offsets."""

from regforge.ir import Cluster, Dim, Peripheral
from regforge.traversal import walk_blocks


def test_blocks_preserve_siblings_and_indexed_cluster_declarations():
    sub = Cluster("SUB", 4)
    ch = Cluster("CH", 16, dim=Dim(4, 8, array=True), clusters=[sub])
    dma = Peripheral("DMA", 256, clusters=[ch, Cluster("GLOBAL", 64)])
    blocks = list(walk_blocks(dma))
    assert [(site.path, site.offset) for site in blocks] == [
        ("DMA", 0),
        ("DMA.CH", 16),
        ("DMA.CH.SUB", 20),
        ("DMA.GLOBAL", 64),
    ]
    assert blocks[0].owner is dma
    assert blocks[2].owner is sub
    assert blocks[2].clusters == (ch, sub)
