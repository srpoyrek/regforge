"""Registers and alternate views in their hardware context."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from regforge.geometry import register_address
from regforge.ir import AlternateSet, Cluster, Field, Peripheral, Register
from regforge.naming import Identifier

from .block import BlockSite, walk_blocks


@dataclass(frozen=True)
class RegisterSite:
    """One register view and its containing block."""

    block: BlockSite
    register: Register
    alternate_set: AlternateSet

    @property
    def parent(self) -> Peripheral | Cluster:
        return self.block.owner

    @property
    def identifier(self) -> Identifier:
        return self.block.identifier.child(self.register.name)

    @property
    def path(self) -> str:
        return str(self.identifier)

    @property
    def relative(self) -> Identifier:
        return Identifier(self.identifier.parts[1:])

    def field_path(self, field: Field) -> str:
        return str(self.identifier.child(field.name))

    @property
    def offset(self) -> int:
        """Offset from the peripheral base in address units, including all cluster offsets."""
        return self.block.offset + self.register.address_offset

    @property
    def address(self) -> int:
        return register_address(self.block.peripheral, self.offset)

    @property
    def alternates(self) -> tuple[Register, ...]:
        return tuple(view for view in self.alternate_set.views if view is not self.register)


def registers_in(block: BlockSite) -> Iterator[RegisterSite]:
    """Visit a single block's own registers in declaration order."""
    for group in block.owner.alternate_sets:
        for register in group.views:
            yield RegisterSite(block, register, group)


def walk_registers(peripheral: Peripheral) -> Iterator[RegisterSite]:
    """Visit registers at the root and in every cluster, including all views."""
    for block in walk_blocks(peripheral):
        yield from registers_in(block)
