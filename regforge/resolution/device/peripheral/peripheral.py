"""Resolve peripheral arrays, inheritance and register name affixes."""

from __future__ import annotations

import copy

from regforge.diagnostics import Finding, Severity
from regforge.ir import (
    Cluster,
    Device,
    Dim,
    DimOrigin,
    Peripheral,
)
from regforge.naming import (
    DimNaming,
    InterruptNaming,
    PeripheralNaming,
)
from regforge.resolution.device.peripheral.dim import DimResolution, _keep_one
from regforge.resolution.device.peripheral.interrupt import InterruptResolution
from regforge.traversal import walk_blocks

from .cluster.cluster import _expand_clusters
from .register.field.enum_set.enum_set import _resolve_enum_bases
from .register.register import _expand_registers, _resolve_register_bases


def _inherit_dims(device: Device, findings: list[Finding]) -> None:
    """Fill partial dimensions from their bases before expanding, in any source order."""
    by_name = {peripheral.name: peripheral for peripheral in device.peripherals}
    resolving: set[int] = set()

    def inherit(peripheral: Peripheral) -> None:
        dim = peripheral.dim
        if dim is None or dim.count is not None or peripheral.derived_from is None:
            return
        base = by_name.get(peripheral.derived_from)
        if base is not None and id(base) not in resolving:
            resolving.add(id(peripheral))
            inherit(base)
            resolving.remove(id(peripheral))
        source = base.dim if base is not None else None
        if source is None or source.count is None:
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{peripheral.name}: inherits <dim> from '{peripheral.derived_from}', "
                    "which declares none -- emitted as one instance",
                )
            )
            _keep_one(peripheral, peripheral.name)
            return
        peripheral.dim = Dim(
            count=source.count,
            increment=dim.increment if dim.increment is not None else source.increment,
            index=dim.index if dim.index is not None else source.index,
            name=dim.name or source.name,
            array_index=dim.array_index or source.array_index,
            header_enum_name=dim.header_enum_name or source.header_enum_name,
        )

    for peripheral in device.peripherals:
        inherit(peripheral)


def expand_dim(device: Device) -> list[Finding]:
    """Validate dimensions, expand named copies and retain bracketed arrays before inheritance."""
    findings: list[Finding] = []
    _inherit_dims(device, findings)
    expanded: list[Peripheral] = []
    for declaration, peripheral in enumerate(device.peripherals):
        peripheral.alternate_sets = _expand_registers(
            peripheral.alternate_sets, peripheral.name, findings
        )
        peripheral.clusters = _expand_clusters(peripheral.clusters, peripheral.name, findings)
        if peripheral.dim is None or peripheral.dim.array:
            expanded.append(peripheral)
            continue
        rule = DimResolution(peripheral.dim, peripheral.name, peripheral.name, peripheral=True)
        findings += rule.findings()
        plan = rule.labels
        if plan is None:
            _keep_one(peripheral, peripheral.name)
            expanded.append(peripheral)
            continue
        if not plan:
            continue
        pattern = rule.pattern
        interrupts = [InterruptResolution(irq, pattern, plan) for irq in peripheral.interrupts]
        for interrupt_rule in interrupts:
            findings += interrupt_rule.findings()
        for index, label in enumerate(plan):
            clone = copy.deepcopy(peripheral)
            clone.dim = None
            clone.expanded_from = peripheral.name
            clone.origin = DimOrigin(peripheral.name, peripheral.dim, index, label, declaration)
            clone.name = DimNaming.expand(pattern, label)
            clone.base_address = peripheral.base_address + clone.origin.offset
            clone.header_struct_name = PeripheralNaming.request(
                peripheral.header_struct_name, peripheral.dim.name
            )
            clone.group_name = PeripheralNaming.group(peripheral.group_name, pattern)
            clone.interrupts = [
                irq
                for irq, assignment in zip(clone.interrupts, interrupts)
                if assignment.applies_to(index)
            ]
            for irq in clone.interrupts:
                irq.name = InterruptNaming.for_copy(irq.name, label)
            expanded.append(clone)
    device.peripherals = expanded
    return findings


def resolve_derived(device: Device) -> list[str]:
    """Copy each derived peripheral's base into it, before defaults resolution."""
    warnings: list[str] = []
    by_name = {peripheral.name: peripheral for peripheral in device.peripherals}
    resolving: set[str] = set()
    done: set[int] = set()

    def ensure(peripheral: Peripheral) -> None:
        if peripheral.derived_from is None or id(peripheral) in done:
            return
        has_layout = bool(peripheral.alternate_sets or peripheral.clusters)
        unchanged = "left as written" if has_layout else "left empty"
        base = by_name.get(peripheral.derived_from)
        if base is None and DimNaming.has_placeholder(peripheral.derived_from):
            # The template is gone once expanded; a file naming it means its
            # copies, and the first copy is the one that carries the base's
            # address, so that is the base. Re-pointed so the family and the
            # checks see a real peripheral.
            copies = [p for p in device.peripherals if p.expanded_from == peripheral.derived_from]
            if copies:
                base = copies[0]
                warnings.append(
                    f"{peripheral.name}: derivedFrom names the template "
                    f"'{peripheral.derived_from}' -- resolved to its first copy, {base.name}"
                )
                peripheral.derived_from = base.name
        if base is None:
            warnings.append(
                f"{peripheral.name}: derivedFrom '{peripheral.derived_from}' -- "
                f"no such peripheral; {unchanged}"
            )
            return
        if peripheral.name in resolving:
            warnings.append(f"{peripheral.name}: derivedFrom cycle -- {unchanged}")
            return
        resolving.add(peripheral.name)
        ensure(base)  # resolve the base first, so chains inherit a full set
        resolving.discard(peripheral.name)
        done.add(id(peripheral))
        if peripheral.prepend_to_name is None:
            peripheral.prepend_to_name = base.prepend_to_name
        if peripheral.append_to_name is None:
            peripheral.append_to_name = base.append_to_name
        if has_layout:
            return
        # Registers and clusters are inherited; interrupts are NOT. An interrupt
        # is per-instance (each peripheral has its own vector), so a derived
        # peripheral uses only its own <interrupt>. Inheriting the base's
        # verbatim would put two peripherals on one vector under the base's
        # name -- almost always a bug, surfaced by check_derived_interrupts().
        peripheral.alternate_sets = [copy.deepcopy(alt) for alt in base.alternate_sets]
        peripheral.clusters = [copy.deepcopy(cluster) for cluster in base.clusters]
        # The addressBlock IS inherited: the footprint (offset/size relative to
        # the base) is identical for every instance of a type.
        if not peripheral.address_blocks:
            peripheral.address_blocks = [copy.deepcopy(block) for block in base.address_blocks]
        # headerStructName is inherited too: it names the shared type, and nRF
        # relies on this -- only SPIM0 carries it, SPIM1/SPIM2 derive from it.
        if not peripheral.header_struct_name:
            peripheral.header_struct_name = base.header_struct_name
        # So are the peripheral-level defaults, where the derived one is silent:
        # this pass runs before defaults resolution, and the copied registers
        # must resolve as the base's do unless the derived peripheral overrides.
        if peripheral.default_size is None:
            peripheral.default_size = base.default_size
        if peripheral.default_access is None:
            peripheral.default_access = base.default_access
        if peripheral.default_reset_value is None:
            peripheral.default_reset_value = base.default_reset_value
        if peripheral.default_reset_mask is None:
            peripheral.default_reset_mask = base.default_reset_mask

    for peripheral in device.peripherals:
        ensure(peripheral)
        for block in walk_blocks(peripheral):
            cluster = block.owner
            if isinstance(cluster, Cluster) and cluster.derived_from is not None:
                warnings.append(
                    f"{block.path}: derivedFrom '{cluster.derived_from}' on a cluster is not "
                    "resolved yet -- the cluster is emitted as written"
                )
    warnings.extend(_resolve_register_bases(device))
    warnings.extend(_resolve_enum_bases(device))
    return warnings


def apply_name_affixes(device: Device) -> None:
    """Ask every peripheral to put its name affixes on the registers below it."""
    for peripheral in device.peripherals:
        peripheral.affix_register_names()
