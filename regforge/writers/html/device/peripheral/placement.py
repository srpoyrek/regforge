"""Where each register of a peripheral sits, with the clusters it is inside."""

from __future__ import annotations

from dataclasses import dataclass

from regforge.ir import AlternateSet, Cluster, Peripheral, Register
from regforge.naming import Identifier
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


def placed_registers(peripheral: Peripheral) -> list[PlacedRegister]:
    """Every register of ``peripheral``, clusters walked, in the order they are declared."""
    placed: list[PlacedRegister] = []
    dim = DimHtml()

    def visit(
        sets: list[AlternateSet],
        clusters: list[Cluster],
        prefix: Identifier,
        base: int,
        note: str | None,
    ) -> None:
        for alternate_set in sets:
            for register in alternate_set.views:
                others = tuple(r for r in alternate_set.views if r is not register)
                placed.append(
                    PlacedRegister(
                        register,
                        str(prefix.child(register.name)),
                        base + register.address_offset,
                        note,
                        tuple(r.name for r in others),
                        others,
                    )
                )
        for cluster in clusters:
            own = dim.note(cluster, "units")
            joined = " -- ".join(n for n in (note, own) if n) or None
            visit(
                cluster.alternate_sets,
                cluster.clusters,
                prefix.child(cluster.name),
                base + cluster.address_offset,
                joined,
            )

    visit(peripheral.alternate_sets, peripheral.clusters, Identifier(), 0, None)
    return placed
