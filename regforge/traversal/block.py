"""Declaration-order traversal of peripherals and their nested clusters."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from regforge.ir import Cluster, Peripheral
from regforge.naming import Identifier


@dataclass(frozen=True)
class BlockSite:
    """The owner of a register list, including its cluster chain and offset in address units."""

    peripheral: Peripheral
    clusters: tuple[Cluster, ...] = ()
    offset: int = 0

    @property
    def owner(self) -> Peripheral | Cluster:
        return self.clusters[-1] if self.clusters else self.peripheral

    @property
    def identifier(self) -> Identifier:
        return Identifier((self.peripheral.name, *(c.name for c in self.clusters)))

    @property
    def path(self) -> str:
        return str(self.identifier)


def walk_blocks(peripheral: Peripheral) -> Iterator[BlockSite]:
    """Visit each declaration once, retaining arrays at their first element."""

    def visit(site: BlockSite) -> Iterator[BlockSite]:
        yield site
        for cluster in site.owner.clusters:
            yield from visit(
                BlockSite(
                    peripheral, (*site.clusters, cluster), site.offset + cluster.address_offset
                )
            )

    yield from visit(BlockSite(peripheral))
