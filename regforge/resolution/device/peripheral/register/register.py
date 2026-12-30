"""Expand register declarations and resolve inherited properties."""

from __future__ import annotations

import copy
from collections.abc import Sequence
from typing import TypeVar

from regforge.diagnostics import Finding
from regforge.ir import (
    AlternateSet,
    Cluster,
    Device,
    DimOrigin,
    Field,
    Peripheral,
    Register,
)
from regforge.naming import (
    DimNaming,
    Identifier,
    RegisterNaming,
)
from regforge.resolution.device.peripheral.dim import DimResolution, _keep_as_array, _keep_one
from regforge.resolution.inheritance import _PATH_SEPARATOR, _first
from regforge.traversal import BlockSite, walk_registers
from regforge.validation.device.peripheral.register.register import RegisterValidation

from .field.field import _expand_fields

_Named = TypeVar("_Named", Cluster, Peripheral, Register)


def _expand_register(
    register: Register, where: str, findings: list[Finding], declaration: int
) -> list[Register]:
    """The registers that replace ``register``: itself, its copies, or none for ``<dim>`` 0."""
    # Fields first, on the template, so every copy carries the expanded set.
    path = str(Identifier((where, register.name)))
    _expand_fields(register, path, findings)
    if register.dim is None or register.dim.array:
        return [register]
    rule = DimResolution(register.dim, register.name, path)
    findings += rule.findings()
    plan = rule.labels
    if rule.keep_array:
        _keep_as_array(register)
        return [register]
    if plan is None:
        _keep_one(register, register.name)
        return [register]
    if not plan:
        return []
    pattern = rule.pattern
    copies: list[Register] = []
    for index, label in enumerate(plan):
        clone = copy.deepcopy(register)
        clone.dim = None
        clone.expanded_from = register.name
        clone.origin = DimOrigin(register.name, register.dim, index, label, declaration)
        clone.name = DimNaming.expand(pattern, label)
        if register.display_name:
            clone.display_name = RegisterNaming.display(register.display_name, label)
        clone.address_offset = register.address_offset + clone.origin.offset
        copies.append(clone)
    return copies


def _expand_registers(
    sets: list[AlternateSet], where: str, findings: list[Finding]
) -> list[AlternateSet]:
    """The sets with every ``%s`` template replaced by its copies, each copy a set of its own."""
    expanded: list[AlternateSet] = []
    for declaration, alternate_set in enumerate(sets):
        if alternate_set.is_alternate:
            for view in alternate_set.views:
                _expand_fields(view, f"{where}.{view.name}", findings)
            expanded.append(alternate_set)
            continue
        register = alternate_set.primary
        replacements = _expand_register(register, where, findings, declaration)
        if len(replacements) == 1 and replacements[0] is register:
            expanded.append(alternate_set)
        else:
            expanded += [AlternateSet((r,), joins=alternate_set.joins) for r in replacements]
    return expanded


def _named(items: Sequence[_Named], wanted: str) -> list[_Named]:
    """The items ``wanted`` names: the one of that name, or every copy of a template."""
    return [
        item
        for item in items
        if DimNaming.matches(item.name, wanted, expanded_from=item.expanded_from)
    ]


def _descend(
    registers: list[Register], clusters: list[Cluster], parts: list[str]
) -> list[Register]:
    """The registers the path ``parts`` names, looking in these registers and clusters."""
    if len(parts) == 1:
        return _named(registers, parts[0])
    found: list[Register] = []
    for cluster in _named(clusters, parts[0]):
        found += _descend(cluster.registers, cluster.clusters, parts[1:])
    return found


def _candidates(site: BlockSite, device: Device, wanted: str) -> list[Register]:
    """The registers ``wanted`` can mean from ``site``, nearest reading first."""
    parts = wanted.split(_PATH_SEPARATOR)
    found = _descend(site.owner.registers, site.owner.clusters, parts)
    if not found:
        found = _descend(site.peripheral.registers, site.peripheral.clusters, parts)
    if not found and len(parts) > 1:
        for peripheral in _named(device.peripherals, parts[0]):
            found += _descend(peripheral.registers, peripheral.clusters, parts[1:])
    return found


def _merged_fields(own: list[Field], base: list[Field]) -> list[Field]:
    """The base's fields with ``own`` laid over them."""
    own_by_name = {field_.name: field_ for field_ in own}
    merged: list[Field] = []
    for field_ in base:
        replacement = own_by_name.pop(field_.name, None)
        merged.append(replacement if replacement is not None else copy.deepcopy(field_))
    return merged + list(own_by_name.values())


def _inherit_register(register: Register, base: Register) -> None:
    """Give ``register`` what it left unsaid from ``base``."""
    register.size = _first(register.size, base.size)
    register.reset_value = _first(register.reset_value, base.reset_value)
    register.reset_mask = _first(register.reset_mask, base.reset_mask)
    register.description = _first(register.description, base.description)
    register.access = _first(register.access, base.access)
    register.display_name = _first(register.display_name, base.display_name)
    register.data_type = _first(register.data_type, base.data_type)
    register.protection = _first(register.protection, base.protection)
    register.modified_write_values = _first(
        register.modified_write_values, base.modified_write_values
    )
    register.read_action = _first(register.read_action, base.read_action)
    register.write_constraint = _first(register.write_constraint, base.write_constraint)
    register.fields = _merged_fields(register.fields, base.fields)


def _resolve_register_bases(device: Device) -> list[str]:
    """Inherit missing register properties and report unresolved references."""
    warnings: list[str] = []
    placed = [site for p in device.peripherals for site in walk_registers(p)]
    site_of = {id(site.register): site.block for site in placed}
    done: set[int] = set()
    resolving: set[int] = set()

    def base_of(register: Register, wanted: str, site: BlockSite) -> Register | None:
        label = f"{site.path}.{register.name}"
        found = _candidates(site, device, wanted)
        if not found:
            warnings.append(
                f"{label}: derivedFrom '{wanted}' -- no such register; nothing inherited"
            )
            return None
        base = found[0]
        if DimNaming.is_copy_template(wanted):
            if register.expanded_from is None:
                warnings.append(
                    f"{label}: derivedFrom names the template '{wanted}' -- resolved to its "
                    f"first copy, {base.name}"
                )
            elif register.origin is not None and register.origin.count == len(found):
                base = found[register.origin.index]
            else:
                siblings = [
                    r for r in site.owner.registers if r.expanded_from == register.expanded_from
                ]
                if len(siblings) == len(found):
                    base = found[siblings.index(register)]
                else:
                    warnings.append(
                        f"{label}: derivedFrom '{wanted}' has {len(found)} copies, not "
                        f"{len(siblings)} -- resolved to the first, {base.name}"
                    )
        if base is register:
            warnings.append(f"{label}: derivedFrom names itself -- nothing inherited")
            return None
        return base

    def resolve(register: Register) -> None:
        wanted = register.derived_from
        if wanted is None or id(register) in done:
            return
        site = site_of[id(register)]
        if id(register) in resolving:
            warnings.append(f"{site.path}.{register.name}: derivedFrom cycle -- left as written")
            return
        resolving.add(id(register))
        base = base_of(register, wanted, site)
        if base is not None:
            resolve(base)
            _inherit_register(register, base)
            if DimNaming.has_placeholder(wanted):
                register.derived_from = base.name  # the template is gone; name what it became
        resolving.discard(id(register))
        done.add(id(register))

    for site in placed:
        resolve(site.register)
    return warnings


RegisterResolution = RegisterValidation
