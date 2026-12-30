"""Resolve references to named enumerations across nested hardware."""

from __future__ import annotations

import copy
from typing import NamedTuple

from regforge.ir import (
    Cluster,
    Device,
    EnumSet,
    EnumUsage,
    Field,
    Peripheral,
    Register,
)
from regforge.naming import (
    DimNaming,
    Identifier,
)
from regforge.resolution.inheritance import _PATH_SEPARATOR, _first
from regforge.traversal import walk_registers
from regforge.validation.device.peripheral.register.field.enum_set.enum_set import EnumSetValidation


class _EnumSite(NamedTuple):
    """Keep each element on the path so references can check its source template."""

    parents: tuple[Peripheral | Cluster | Register | Field, ...]
    enum_set: EnumSet

    @property
    def path(self) -> tuple[str, ...]:
        return tuple(parent.name for parent in self.parents)


def _enum_sites(device: Device) -> list[_EnumSite]:
    """Keep source declarations for every segment of an enum reference."""
    sites: list[_EnumSite] = []
    for peripheral in device.peripherals:
        for site in walk_registers(peripheral):
            for field_ in site.register.fields:
                parents = (peripheral, *site.block.clusters, site.register, field_)
                sites += [_EnumSite(parents, group) for group in field_.enum_sets]
    return sites


def _ends_with(site: _EnumSite, parts: list[str]) -> bool:
    """Match the literal set name and the supplied suffix of its hardware path."""
    if site.enum_set.name != parts[-1] or len(parts) > len(site.parents) + 1:
        return False
    return all(
        DimNaming.matches(parent.name, part, expanded_from=parent.expanded_from)
        for parent, part in zip(reversed(site.parents), reversed(parts[:-1]))
    )


def _shared(left: tuple[str, ...], right: tuple[str, ...]) -> int:
    """How many names two paths start with in common: the nearer two sets are, the more."""
    count = 0
    for a, b in zip(left, right):
        if a != b:
            break
        count += 1
    return count


def _inherit_enum_set(enum_set: EnumSet, base: EnumSet) -> None:
    """Make ``enum_set`` a copy of ``base``, keeping what it states itself."""
    if not enum_set.values:
        enum_set.values = copy.deepcopy(base.values)
    if enum_set.usage is EnumUsage.READ_WRITE:
        enum_set.usage = base.usage
    enum_set.header_enum_name = _first(enum_set.header_enum_name, base.header_enum_name)


def _resolve_enum_bases(device: Device) -> list[str]:
    """Copy each derived enumerated set's base into it, as :func:`resolve_derived` does."""
    warnings: list[str] = []
    sites = _enum_sites(device)
    site_of = {id(site.enum_set): site for site in sites}
    done: set[int] = set()
    resolving: set[int] = set()

    def base_of(site: _EnumSite, wanted: str) -> EnumSet | None:
        label = str(Identifier(site.path))
        parts = wanted.split(_PATH_SEPARATOR)
        found = [c for c in sites if c is not site and _ends_with(c, parts)]
        if not found:
            warnings.append(
                f"{label}: derivedFrom '{wanted}' -- no such enumeratedValues; nothing inherited"
            )
            return None
        nearest = max(_shared(c.path, site.path) for c in found)
        best = [c for c in found if _shared(c.path, site.path) == nearest]
        if len(best) > 1:
            first = str(Identifier(best[0].path))
            warnings.append(
                f"{label}: derivedFrom '{wanted}' names {len(best)} equally near sets -- "
                f"used the first, in {first}"
            )
        return best[0].enum_set

    def resolve(site: _EnumSite) -> None:
        wanted = site.enum_set.derived_from
        if wanted is None or id(site.enum_set) in done:
            return
        if id(site.enum_set) in resolving:
            warnings.append(
                f"{str(Identifier(site.path))}: derivedFrom '{wanted}' is a cycle -- "
                "left as written"
            )
            return
        resolving.add(id(site.enum_set))
        base = base_of(site, wanted)
        if base is not None:
            resolve(site_of[id(base)])
            _inherit_enum_set(site.enum_set, base)
        resolving.discard(id(site.enum_set))
        done.add(id(site.enum_set))

    for site in sites:
        resolve(site)
    return warnings


EnumSetResolution = EnumSetValidation
