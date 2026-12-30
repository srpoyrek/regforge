"""Declared ranges, unowned gaps and overlapping peripherals."""

from __future__ import annotations

from regforge.diagnostics import Finding, Severity
from regforge.geometry import (
    cluster_span_units,
    peripheral_ranges,
    register_span_units,
    units_to_bytes,
)
from regforge.ir import Cluster, Device, Peripheral, Register
from regforge.layout import LayoutError, peripheral_layout

MAX_UNOWNED_GAP_BYTES = 2


def check_unowned_gaps(device: Device) -> list[Finding]:
    """Flag padding a peripheral emits over space no ``addressBlock`` claims."""
    findings: list[Finding] = []
    unit_bits = device.address_unit_bits
    for peripheral in device.peripherals:
        spans = sorted(
            (
                units_to_bytes(block.offset, unit_bits),
                units_to_bytes(block.offset + block.size, unit_bits),
            )
            for block in peripheral.address_blocks
        )
        try:
            slots = peripheral_layout(peripheral, unit_bits)
        except LayoutError:
            continue  # overlapping registers: a different check's story
        for slot in slots:
            if not slot.is_reserved:
                continue
            uncovered = _uncovered_bytes(slot.offset, slot.offset + slot.gap_bytes, spans)
            if uncovered > MAX_UNOWNED_GAP_BYTES:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{peripheral.name}: [{slot.offset:#x}, "
                        f"{slot.offset + slot.gap_bytes:#x}) is padded into the struct "
                        f"but {uncovered} byte(s) of it lie outside every declared "
                        "addressBlock -- the peripheral never claimed that space",
                    )
                )
    return findings


def _uncovered_bytes(start: int, end: int, spans: list[tuple[int, int]]) -> int:
    """Bytes of ``[start, end)`` that no span in ``spans`` covers."""
    uncovered = 0
    cursor = start
    for span_start, span_end in spans:
        if span_start > cursor:
            uncovered += min(span_start, end) - cursor
        cursor = max(cursor, span_end)
        if cursor >= end:
            return uncovered
    return uncovered + (end - cursor)


def check_address_blocks(device: Device) -> list[Finding]:
    """Check register coverage and overlaps within the declared address blocks."""
    findings: list[Finding] = []
    unit_bits = device.address_unit_bits
    outside_block = (
        "outside the peripheral's registers addressBlock(s) -- the block under-declares "
        "the footprint"
    )
    for peripheral in device.peripherals:
        blocks = peripheral.address_blocks
        registers_blocks = [b for b in blocks if b.usage in (None, "registers")]
        members: list[tuple[Register | Cluster, int, int]] = []
        for register in peripheral.registers:
            span = register_span_units(register, unit_bits)
            members.append((register, register.address_offset, span))
        for cluster in peripheral.clusters:
            span = cluster_span_units(cluster, unit_bits)
            members.append((cluster, cluster.address_offset, span))
        # Copies of one <dim> template are reported together: sixteen near-identical
        # lines would bury the one declaration that needs fixing.
        by_template: dict[tuple[str, int, bool], list[tuple[str, int]]] = {}
        totals: dict[tuple[str, int, bool], int] = {}
        for member, start, span in members:
            if not registers_blocks:
                continue
            key = (
                member.expanded_from or "",
                member.origin.declaration if member.origin is not None else 0,
                isinstance(member, Cluster),
            )
            totals[key] = totals.get(key, 0) + 1
            end = start + span
            if any(b.offset <= start and end <= b.offset + b.size for b in registers_blocks):
                continue
            if member.expanded_from is not None:
                by_template.setdefault(key, []).append((member.name, start))
                continue
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{peripheral.name}.{member.name}: at offset {start:#x} lies {outside_block}",
                )
            )
        for key, copies in by_template.items():
            template, total = key[0], totals[key]
            if len(copies) == 1:
                ((name, start),) = copies
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{peripheral.name}.{name}: at offset {start:#x} lies {outside_block} "
                        f"(a copy expanded from {template})",
                    )
                )
                continue
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{peripheral.name}.{template}: {copies[0][0]}..{copies[-1][0]} "
                    f"({len(copies)} of its {total} copies, from offset {copies[0][1]:#x}) lie "
                    f"{outside_block}",
                )
            )
        for i in range(len(blocks)):
            for j in range(i + 1, len(blocks)):
                first, second = blocks[i], blocks[j]
                if first.offset < second.offset + second.size and second.offset < (
                    first.offset + first.size
                ):
                    findings.append(
                        Finding(
                            Severity.WARNING,
                            f"{peripheral.name}: addressBlocks at offsets "
                            f"{first.offset:#x} and {second.offset:#x} overlap",
                        )
                    )
    return findings


def check_peripheral_overlap(device: Device) -> list[Finding]:
    """Flag two peripherals occupying overlapping address ranges."""
    findings: list[Finding] = []
    unit_bits = device.address_unit_bits
    extents: list[tuple[Peripheral, int, int]] = []  # (peripheral, start, end)
    for peripheral in device.peripherals:
        for start, end in peripheral_ranges(peripheral, unit_bits):
            extents.append((peripheral, start, end))
    for i in range(len(extents)):
        for j in range(i + 1, len(extents)):
            first, start_a, end_a = extents[i]
            second, start_b, end_b = extents[j]
            if first is second:
                continue  # a peripheral's own blocks are check_address_blocks's job
            if start_a < end_b and start_b < end_a:
                findings.append(
                    Finding(
                        Severity.ERROR,
                        f"{first.name} and {second.name} occupy overlapping address ranges "
                        f"[{start_a:#x}, {end_a:#x}) / [{start_b:#x}, {end_b:#x}) -- "
                        f"not declared as alternatePeripheral{_overlap_origin(first, second)}",
                    )
                )
    return findings


def _overlap_origin(first: Peripheral, second: Peripheral) -> str:
    """Point an overlap at the ``<dim>`` declaration behind it, when there is one."""
    if (
        first.expanded_from is not None
        and first.expanded_from == second.expanded_from
        and (first.origin is None or second.origin is None or first.origin.key == second.origin.key)
    ):
        return (
            f" -- both expanded from one <dim> declaration ({first.expanded_from}): its "
            "dimIncrement is smaller than the footprint"
        )
    notes = [
        f"{peripheral.name} was expanded from {peripheral.expanded_from}"
        for peripheral in (first, second)
        if peripheral.expanded_from is not None
    ]
    return f" -- {'; '.join(notes)}" if notes else ""
