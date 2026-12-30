"""Static consistency checks over the IR (the core of ``regforge check``).

These checks read only parsed IR fields, so they run the moment a device
loads -- no emitter, target, or external tool involved. Findings are advisory
(:attr:`Severity.WARNING`) unless they encode an internal contradiction that
no real hardware could satisfy (:attr:`Severity.ERROR`): a bus that cannot
address a whole unit is impossible; a register wider than the bus is merely
unusual (a multi-access register), so a human decides.
"""

from __future__ import annotations

from collections.abc import Iterator

from .families import first_divergence, layout_signature
from .finding import Finding as Finding
from .finding import Severity as Severity
from .ir import Cluster, Device, Peripheral, Register, walk_clusters
from .layout import (
    LayoutError,
    cluster_element_units,
    cluster_span_units,
    peripheral_layout,
    register_span_units,
    registers_end,
    union_naming,
    units_to_bytes,
)
from .resolution import collect

#: One past the last address the C writer's ``UL`` literals can hold. regforge
#: assumes 32-bit addresses today; a device that reaches beyond is an error.
ADDRESS_LIMIT = 1 << 32


def _is_power_of_two(value: int) -> bool:
    """True for 8, 16, 32, 64, 128, ... -- any valid bit width, now or future.

    Bus and address-unit widths are always powers of two; a non-power (7, 24,
    33) signals a typo. Testing the property instead of a hardcoded list keeps
    the check correct as wider buses appear, without editing this file.
    """
    return value > 0 and (value & (value - 1)) == 0


def _clusters_with_offsets(
    clusters: list[Cluster], where: str, base: int
) -> Iterator[tuple[str, Cluster, int]]:
    """Every cluster, depth first, with its dotted path and its offset from the peripheral."""
    for cluster in clusters:
        path = f"{where}.{cluster.name}"
        offset = base + cluster.address_offset
        yield path, cluster, offset
        yield from _clusters_with_offsets(cluster.clusters, path, offset)


def _registers_with_offsets(peripheral: Peripheral) -> Iterator[tuple[str, int, Register]]:
    """Every register of ``peripheral``, clusters included, with its path and offset.

    The offset is from the peripheral base, in address units; a register inside
    an array cluster is reported at its first element's position.
    """
    for register in peripheral.registers:
        yield f"{peripheral.name}.{register.name}", register.address_offset, register
    for path, cluster, base in _clusters_with_offsets(peripheral.clusters, peripheral.name, 0):
        for register in cluster.registers:
            yield f"{path}.{register.name}", base + register.address_offset, register


def check_address_math(device: Device) -> list[Finding]:
    """Check that address units, bus width, register sizes and array strides agree.

    The pair ``(address_unit_bits, bus_width)`` defines the device's address
    math; every register's size and offset must be consistent with it, and an
    array's stride must at least cover one element -- a register, cluster or
    field array whose elements overlap is a contradiction no hardware can
    satisfy (``ERROR``). Registers inside clusters are checked at their offset
    from the peripheral. Strides and widths are compared only once sizes are
    resolved. A field reaching past its register's width is reported by
    :class:`~regforge.resolution.FieldResolution`.
    """
    findings: list[Finding] = []
    unit_bits = device.address_unit_bits
    bus_width = device.bus_width

    if not _is_power_of_two(unit_bits):
        findings.append(
            Finding(
                Severity.WARNING,
                f"addressUnitBits={unit_bits} is not a power of two "
                "-- likely a vendor-file typo",
            )
        )
    if bus_width < unit_bits:
        findings.append(
            Finding(
                Severity.ERROR,
                f"width={bus_width} < addressUnitBits={unit_bits}: "
                "the bus is narrower than a single address unit",
            )
        )
    elif bus_width % unit_bits != 0:
        findings.append(
            Finding(
                Severity.ERROR,
                f"width={bus_width} is not a multiple of addressUnitBits={unit_bits}: "
                "the bus cannot make whole-unit accesses",
            )
        )

    for peripheral in device.peripherals:
        for path, cluster, _ in _clusters_with_offsets(peripheral.clusters, peripheral.name, 0):
            if cluster.dim is None:
                continue
            contents = cluster_element_units(cluster, unit_bits)
            if cluster.dim.copies_overlap(contents):
                findings.append(
                    Finding(
                        Severity.ERROR,
                        f"{path}[{cluster.dim.length}]: stride {cluster.dim.stride} address "
                        f"unit(s) is smaller than the cluster's contents ({contents}) -- "
                        "the array's elements overlap",
                    )
                )
        for name, offset, register in _registers_with_offsets(peripheral):
            for field_ in register.fields:
                if field_.dim is not None and field_.dim.copies_overlap(field_.bit_width):
                    findings.append(
                        Finding(
                            Severity.ERROR,
                            f"{name}.{field_.name}[{field_.dim.length}]: increment "
                            f"{field_.dim.stride} bit(s) is smaller than the "
                            f"{field_.bit_width}-bit field -- the array's elements overlap",
                        )
                    )
            if register.size is None:
                continue  # size checks need a resolved size; nothing to check here
            if register.size > bus_width:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{name}: register size {register.size} > bus width {bus_width} "
                        "-- a multi-access register, or a vendor error",
                    )
                )
            if register.size % unit_bits != 0:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{name}: register size {register.size} is not a whole number "
                        f"of address units ({unit_bits})",
                    )
                )
            units_per_register = register.size // unit_bits
            if units_per_register and offset % units_per_register != 0:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{name}: offset {offset:#x} is misaligned "
                        f"for a {register.size}-bit register",
                    )
                )
            if register.dim is not None:
                stride = register.dim.stride
                count = register.dim.length
                if register.dim.copies_overlap(units_per_register):
                    findings.append(
                        Finding(
                            Severity.ERROR,
                            f"{name}[{count}]: stride {stride} address unit(s) is smaller "
                            f"than the {register.size}-bit element -- the array's "
                            "elements overlap",
                        )
                    )
                elif stride > units_per_register and register.dim.array:
                    findings.append(
                        Finding(
                            Severity.WARNING,
                            f"{name}[{count}]: array stride {stride} address unit(s) != "
                            f"element size {units_per_register} -- emitted as separate "
                            f"members {register.name}0..{register.name}{count - 1} with "
                            f"padding between; the {register.name}({register.name.lower()}_index) "
                            "macro still steps "
                            "by the stride",
                        )
                    )
        # regforge assumes 32-bit addresses: a peripheral reaching past them is a
        # contradiction for every writer that emits 32-bit literals.
        base = units_to_bytes(peripheral.base_address, unit_bits)
        end = base + registers_end(peripheral, unit_bits)
        for block in peripheral.address_blocks:
            end = max(end, base + units_to_bytes(block.offset + block.size, unit_bits))
        if end > ADDRESS_LIMIT:
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{peripheral.name}: reaches {end:#x}, past the 32-bit address space"
                    f"{_origin(peripheral)}",
                )
            )
    return findings


def _origin(element: Peripheral | Cluster | Register) -> str:
    """A note naming the ``<dim>`` template a copy came from, or nothing."""
    if element.expanded_from is None:
        return ""
    return f" (a copy expanded from {element.expanded_from})"


def check_derived_chains(device: Device) -> list[Finding]:
    """Flag ``derivedFrom`` chains deeper than one level.

    A chain (A derives from B derives from C) is legal but rare, and handled
    inconsistently by other SVD tools -- a portability hazard worth surfacing.
    Depth 1 (the common ``UART1 derivedFrom UART0``) is fine.
    """
    findings: list[Finding] = []
    by_name = {peripheral.name: peripheral for peripheral in device.peripherals}
    for peripheral in device.peripherals:
        depth = 0
        seen: set[str] = set()
        current = peripheral
        while current.derived_from is not None and current.derived_from in by_name:
            if current.name in seen:  # cycle guard
                break
            seen.add(current.name)
            current = by_name[current.derived_from]
            depth += 1
        if depth > 1:
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{peripheral.name}: derivedFrom chain is {depth} levels deep -- "
                    "legal but bug-prone in some SVD tools (portability hazard)",
                )
            )
    return findings


def check_derived_interrupts(device: Device) -> list[Finding]:
    """Flag interrupt mistakes on ``derivedFrom`` peripherals.

    An interrupt is per-instance: a derived peripheral shares its base's register
    layout but has its own vector, so regforge does not inherit ``<interrupt>``
    across ``derivedFrom`` (see :func:`regforge.resolve.resolve_derived`). Two
    vendor-file bugs follow, both of which stock tooling accepts silently:

    * **omission** -- the derived peripheral declares no interrupt while its base
      has one. Per the SVD spec it would silently inherit the base's vector (two
      peripherals, one vector, undeclared); regforge does not, so the derived
      peripheral ends up with no vector at all.
    * **copy-paste** -- the derived peripheral declares an interrupt whose value
      equals the base's. A distinct instance almost always needs its own vector.
    """
    findings: list[Finding] = []
    by_name = {peripheral.name: peripheral for peripheral in device.peripherals}
    for peripheral in device.peripherals:
        if peripheral.derived_from is None:
            continue
        base = by_name.get(peripheral.derived_from)
        if base is None or not base.interrupts:
            continue
        if not peripheral.interrupts:
            vectors = ", ".join(str(interrupt.value) for interrupt in base.interrupts)
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{peripheral.name}: derivedFrom '{base.name}' but declares no "
                    f"interrupt of its own; per SVD spec it would inherit the base's "
                    f"vector(s) ({vectors}) -- two peripherals on one vector. regforge "
                    f"treats interrupts as per-instance and does not inherit, so "
                    f"{peripheral.name} has no vector; declare its own <interrupt>.",
                )
            )
            continue
        base_values = {interrupt.value for interrupt in base.interrupts}
        for interrupt in peripheral.interrupts:
            if interrupt.value in base_values:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{peripheral.name}: interrupt '{interrupt.name}' uses vector "
                        f"{interrupt.value}, identical to its base '{base.name}' -- a "
                        f"derived instance almost always needs its own vector "
                        f"(likely a copy-paste).",
                    )
                )
    return findings


def check_group_divergence(device: Device) -> list[Finding]:
    """Warn when a ``groupName`` covers peripherals with different layouts.

    ``groupName`` is a label, not a structural claim: vendors apply one name to
    genuinely different silicon (STM32's advanced vs general-purpose timers).
    Trusting it as a single type is how ``TIM2->BDTR`` compiles against a
    reserved address in stock headers. Flagging divergence is the evidence that a
    vendor's family labels cannot be trusted unverified.
    """
    findings: list[Finding] = []
    groups: dict[str, list] = {}
    for peripheral in device.peripherals:
        if peripheral.group_name:
            groups.setdefault(peripheral.group_name, []).append(peripheral)
    for group, members in groups.items():
        by_signature: dict[tuple, list] = {}
        for member in members:
            by_signature.setdefault(layout_signature(member), []).append(member)
        if len(by_signature) > 1:
            signatures = list(by_signature)
            register = first_divergence(signatures[0], signatures[1])
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"groupName '{group}': members have differing layouts "
                    f"(first differs at {register}) -- the label is not one verified "
                    "type; regforge emits separate types",
                )
            )
    return findings


#: Uncovered padding, in bytes, tolerated inside a peripheral before it is
#: reported. Two bytes absorbs the sub-word alignment holes vendors leave
#: constantly (the median gap across a 2,499-gap survey is 2 bytes) while still
#: naming anything the peripheral pads over without having claimed it.
MAX_UNOWNED_GAP_BYTES = 2


def check_unowned_gaps(device: Device) -> list[Finding]:
    """Flag padding a peripheral emits over space no ``addressBlock`` claims.

    A C struct cannot have holes, so the space between two registers becomes
    RESERVED padding. That is honest while some block covers the range -- the
    vendor declared the peripheral owns it, and a sifive PLIC really does span
    64 MB. Where no block covers it, regforge is inventing a claim: esp32's UART
    puts ``TX_FIFO`` 0x200C0000 past its register window, and the emitted struct
    grows a 537 MB reserved array that nothing in the source declares.

    The padding is still emitted -- the offsets it produces are correct, and
    splitting the peripheral would deny a footprint the vendor may simply have
    described badly. This says so rather than passing it off as a real layout.
    """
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
    """Bytes of ``[start, end)`` that no span in ``spans`` covers.

    ``spans`` must be sorted by start. Walks a cursor forward through the
    overlapping-or-not block ranges, accumulating whatever they skip over.
    """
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
    """Check a peripheral's registers lie within its declared ``registers``
    addressBlock(s), and that a peripheral's own blocks do not overlap.

    ``addressBlock`` is the vendor's footprint contract; CMSIS discards it. A
    register beyond the block means the block under-declares the peripheral, and
    two blocks of one peripheral overlapping is a self-contradiction -- both are
    real vendor-file bugs, surfaced here (advisory ``WARNING``). An array is
    measured to its last element, and a cluster as one extent covering its
    every member and element.
    """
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
    """Flag two peripherals occupying overlapping address ranges (completes B2).

    Each peripheral's extent is its ``addressBlock`` interval(s)
    ``[base+offset, base+offset+size)``, or -- absent a block -- the span of its
    registers. Two different peripherals whose extents intersect claim the same
    bytes: a hardware contradiction unless declared as ``alternatePeripheral``
    (the nRF shared-engine case). regforge does not parse ``alternatePeripheral``
    yet, so for now **every** overlap is flagged (``ERROR``); suppression for
    declared alternates is the remaining B2 piece (see TODO).
    """
    findings: list[Finding] = []
    unit_bits = device.address_unit_bits
    extents: list[tuple[Peripheral, int, int]] = []  # (peripheral, start, end)
    for peripheral in device.peripherals:
        base = peripheral.base_address
        if peripheral.address_blocks:
            for block in peripheral.address_blocks:
                start = base + units_to_bytes(block.offset, unit_bits)
                extents.append((peripheral, start, start + units_to_bytes(block.size, unit_bits)))
        else:
            span = registers_end(peripheral, unit_bits)
            extents.append((peripheral, base, base + max(span, 1)))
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
    """Point an overlap at the ``<dim>`` declaration behind it, when there is one.

    Two copies of one template overlapping means the template's stride is
    smaller than its footprint: that is what to fix, not the copies. One copy
    running into another peripheral is easy to miss by eye, because the base
    peripheral looks fine; the note says which copy it was.
    """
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


def check_alternate_registers(device: Device) -> list[Finding]:
    """Declared views of one register must agree where a register has one truth.

    Two ``alternateRegister`` views describe one word, so they cannot reset
    to two values: differing ``resetValue`` is the file contradicting itself
    (``WARNING``; the header emits each view's own). And the union that
    holds the views is named after their common prefix unless a sibling
    member already carries that name, in which case the fallback naming is
    reported so the odder spelling is not a surprise.
    """
    findings: list[Finding] = []
    for peripheral in device.peripherals:
        blocks = [(peripheral.name, peripheral.alternate_sets, peripheral.clusters)]
        blocks += [
            (path, cluster.alternate_sets, cluster.clusters)
            for path, cluster in walk_clusters(peripheral.clusters, peripheral.name)
        ]
        for where, sets, clusters in blocks:
            for alternate_set in sets:
                if not alternate_set.is_alternate:
                    continue
                primary = alternate_set.primary.name
                views = list(alternate_set.views)
                resets = {v.name: v.reset_value for v in views if v.reset_value is not None}
                if len(set(resets.values())) > 1:
                    listed = ", ".join(f"{name}=0x{value:X}" for name, value in resets.items())
                    findings.append(
                        Finding(
                            Severity.WARNING,
                            f"{where}.{primary}: alternate views disagree on resetValue "
                            f"({listed}) -- one register has one reset",
                        )
                    )
                siblings = {
                    view.name
                    for other in sets
                    if other is not alternate_set
                    for view in other.views
                } | {c.name for c in clusters}
                name, _, collision = union_naming(views, siblings)
                if collision is not None:
                    findings.append(
                        Finding(
                            Severity.WARNING,
                            f"{where}.{primary}: {collision} -- the union is named {name} "
                            "and its views keep their full names",
                        )
                    )
    return findings


def check_names(device: Device) -> list[Finding]:
    """Report duplicate final names within the device and each peripheral or cluster."""
    findings: list[Finding] = []

    def check(parent: Device | Peripheral | Cluster, path: str) -> None:
        seen: dict[str, int] = {}
        members: list[Peripheral | Register | Cluster]
        if isinstance(parent, Device):
            members = list(parent.peripherals)
        else:
            members = [*parent.registers, *parent.clusters]
        for member in members:
            position = (
                member.base_address if isinstance(member, Peripheral) else member.address_offset
            )
            if member.name in seen:
                unit = "base addresses" if isinstance(parent, Device) else "offsets"
                findings.append(
                    Finding(
                        Severity.ERROR,
                        f"{path}.{member.name}: duplicate name at {unit} "
                        f"{seen[member.name]:#x} and {position:#x}",
                    )
                )
            else:
                seen[member.name] = position

    check(device, device.name)
    for peripheral in device.peripherals:
        check(peripheral, peripheral.name)
        for path, cluster in walk_clusters(peripheral.clusters, peripheral.name):
            check(cluster, path)
    return findings


def check_element_rules(device: Device) -> list[Finding]:
    """The rules each element carries itself, collected from :mod:`regforge.resolution`.

    Today that is the fields, their bits and their enumerated sets: a field past its
    register's width, two fields on one bit or with one name, and in each field's sets an
    entry the field cannot hold, entries on one number, a repeated entry name and two sets
    of one direction. A write behaviour beside an access that cannot write, and a read
    action beside one that cannot read, are reported on a field or a register; so are a
    field whose access goes beyond its register's, a set that describes only what its
    field's access forbids, and a data type of another width than its register. The other
    elements keep their rules in the checks above until they get a resolution class of
    their own.
    """
    return collect(device)


#: Every consistency check, run in order by :func:`run_checks`. Add a new check
#: here and it is picked up by the CLI and any other caller automatically.
ALL_CHECKS = (
    check_address_math,
    check_address_blocks,
    check_unowned_gaps,
    check_peripheral_overlap,
    check_derived_chains,
    check_derived_interrupts,
    check_group_divergence,
    check_alternate_registers,
    check_names,
    check_element_rules,
)


def run_checks(device: Device) -> list[Finding]:
    """Run every consistency check over ``device`` and return all findings."""
    findings: list[Finding] = []
    for check in ALL_CHECKS:
        findings.extend(check(device))
    return findings
