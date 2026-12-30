"""Where each register of a peripheral sits, with the clusters it is inside."""

from __future__ import annotations

from dataclasses import dataclass

from regforge.ir import Peripheral, Register
from regforge.traversal import registers_in, walk_blocks
from regforge.writers.html.device.peripheral.dim import DimHtml


@dataclass(frozen=True)
class PlacedRegister:
    """A register together with where it sits in its peripheral.

    Attributes:
        register: The register.
        path: Its name with the clusters around it, ``CH.CTRL``.
        offset: Its distance from the peripheral's base, in address units.
        note: What the clusters around it are, when they are arrays; else ``None``.
        alternates: The names of the other views of its word, when it shares it with any.
    """

    register: Register
    path: str
    offset: int
    note: str | None
    alternates: tuple[str, ...] = ()
    alternate_views: tuple[Register, ...] = ()
    address: int | None = None


def placed_registers(peripheral: Peripheral) -> list[PlacedRegister]:
    """Every register of ``peripheral``, clusters walked, in the order they are declared."""
    placed: list[PlacedRegister] = []
    dim = DimHtml()

    for block in walk_blocks(peripheral):
        notes = (dim.note(cluster, "units") for cluster in block.clusters)
        note = " -- ".join(n for n in notes if n) or None
        for site in registers_in(block):
            others = site.alternates
            placed.append(
                PlacedRegister(
                    site.register,
                    str(site.relative),
                    site.offset,
                    note,
                    tuple(r.name for r in others),
                    others,
                    site.address,
                )
            )
    return placed
