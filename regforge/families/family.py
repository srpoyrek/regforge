"""A compatible set of peripheral instances."""

from __future__ import annotations

from dataclasses import dataclass

from regforge.ir import Peripheral


@dataclass
class Family:
    """A named type with its defining peripheral, instances and any split or rename note."""

    name: str
    type_source: Peripheral
    instances: tuple[Peripheral, ...]
    note: str | None = None
