"""Choose one C type per compatible set of peripherals and honour requested type names."""

from __future__ import annotations

from dataclasses import dataclass

from .ir import AlternateSet, Cluster, Device, Peripheral, Register


@dataclass
class Family:
    """A named type with its defining peripheral, instances and any split or rename note."""

    name: str
    type_source: Peripheral
    instances: tuple[Peripheral, ...]
    note: str | None = None


def _chain_root(peripheral: Peripheral, by_name: dict[str, Peripheral]) -> Peripheral:
    """The peripheral at the top of this one's ``derivedFrom`` chain."""
    seen: set[str] = set()
    current = peripheral
    while current.derived_from is not None and current.derived_from in by_name:
        if current.name in seen:  # cycle guard
            break
        seen.add(current.name)
        current = by_name[current.derived_from]
    return current


def _family_key(peripheral: Peripheral, by_name: dict[str, Peripheral]) -> str:
    """The family a peripheral belongs to: chain root's groupName, else its name."""
    root = _chain_root(peripheral, by_name)
    return root.group_name or root.name


def family_name(source: Peripheral, fallback: str) -> str:
    """An explicit headerStructName or expanded dimName takes priority over the fallback."""
    return source.header_struct_name or fallback


def _shape(dim) -> tuple[int, int] | None:
    """An array's (count, increment), or ``None`` for a single element."""
    return (dim.count, dim.increment) if dim is not None else None


def _register_signature(register: Register, alternates: tuple[str, ...]) -> tuple:
    return (
        register.name,
        register.address_offset,
        register.size,
        register.access,
        _shape(register.dim),
        alternates,
    )


def _register_signatures(sets: list[AlternateSet]) -> tuple:
    """Each register's signature, in offset order, with the views that share its word."""
    return tuple(
        _register_signature(view, alternate_set.names if alternate_set.is_alternate else ())
        for alternate_set in sorted(sets, key=lambda alternate_set: alternate_set.address_offset)
        for view in alternate_set.views
    )


def cluster_signature(cluster: Cluster) -> tuple:
    """A cluster's shape: its name, offset and array shape, then its registers and
    nested clusters. Slices ``[2:]`` describe the contents alone, which is what two
    clusters must share to share one emitted type."""
    registers = _register_signatures(cluster.alternate_sets)
    clusters = tuple(
        cluster_signature(inner)
        for inner in sorted(cluster.clusters, key=lambda c: c.address_offset)
    )
    return (cluster.name, cluster.address_offset, _shape(cluster.dim), registers, clusters)


def layout_signature(peripheral: Peripheral) -> tuple:
    """Compare register, cluster and block layout independently of requested C type names."""
    registers = _register_signatures(peripheral.alternate_sets)
    clusters = tuple(
        cluster_signature(cluster)
        for cluster in sorted(peripheral.clusters, key=lambda c: c.address_offset)
    )
    blocks = tuple(
        (block.offset, block.size, block.usage)
        for block in sorted(peripheral.address_blocks, key=lambda b: (b.offset, b.size))
    )
    return (registers, clusters, blocks)


def _first_named_difference(left: tuple, right: tuple) -> str | None:
    """The name of the first entry differing between two name-keyed tuples, if any."""
    names_left = [entry[0] for entry in left]
    names_right = [entry[0] for entry in right]
    only_one_side = set(names_left) ^ set(names_right)
    if only_one_side:
        return sorted(only_one_side)[0]  # present on one side only
    for entry_left, entry_right in zip(left, right):
        if entry_left != entry_right:
            return entry_left[0]  # same name, differing shape
    return None


def first_divergence(left: tuple, right: tuple) -> str:
    """Name where two layout signatures first differ: a register, a cluster, or the blocks."""
    left_registers, left_clusters, left_blocks = left
    right_registers, right_clusters, right_blocks = right
    register = _first_named_difference(left_registers, right_registers)
    if register is not None:
        return register
    cluster = _first_named_difference(left_clusters, right_clusters)
    if cluster is not None:
        return cluster
    if left_blocks != right_blocks:
        return "addressBlock"  # same members, different declared footprint
    return "layout"


def cluster_type_names(clusters: list[Cluster]) -> tuple:
    """The requested nested C types in the same offset order as the layout signature."""
    return tuple(
        ((c.header_struct_name or c.name).lower(), cluster_type_names(c.clusters))
        for c in sorted(clusters, key=lambda c: c.address_offset)
    )


def _split_reason(left: Peripheral, right: Peripheral) -> tuple[str, str]:
    """Distinguish a change to the register map from a request for a different type."""
    a, b = layout_signature(left), layout_signature(right)
    if a != b:
        return "layout", first_divergence(a, b)
    if (left.header_struct_name or None) != (right.header_struct_name or None):
        return "type name", "headerStructName"
    return "type name", "cluster type name"


def group_families(device: Device) -> list[Family]:
    """Group by root label, then split by layout and requested type names."""
    by_name = {peripheral.name: peripheral for peripheral in device.peripherals}

    groups: dict[str, list[Peripheral]] = {}
    for peripheral in device.peripherals:
        groups.setdefault(_family_key(peripheral, by_name), []).append(peripheral)

    families: list[Family] = []
    for key, members in groups.items():
        buckets: dict[tuple, list[Peripheral]] = {}
        for member in members:
            signature = (
                layout_signature(member),
                member.header_struct_name or None,
                cluster_type_names(member.clusters),
            )
            buckets.setdefault(signature, []).append(member)

        if len(buckets) == 1:
            (bucket,) = buckets.values()
            source = next((m for m in bucket if m.derived_from is None), bucket[0])
            families.append(
                Family(
                    name=family_name(source, key),
                    type_source=source,
                    instances=tuple(bucket),
                )
            )
            continue

        # A matching instance wins even when another member supplies its layout.
        subgroups = sorted(buckets.values(), key=len, reverse=True)
        sources = [next((m for m in g if m.derived_from is None), g[0]) for g in subgroups]
        keeper = next(
            (
                i
                for i, group in enumerate(subgroups)
                if any(p.name.lower() == key.lower() for p in group)
            ),
            0,
        )
        summary = " | ".join(",".join(m.name for m in group) for group in subgroups)
        kept = sources[keeper]
        for index, (group, source) in enumerate(zip(subgroups, sources)):
            if index == keeper:
                reason, difference = _split_reason(kept, sources[1 if keeper == 0 else 0])
                detail = f"first differs at {difference}"
            else:
                reason, difference = _split_reason(kept, source)
                detail = f"{source.name} first differs from {kept.name} at {difference}"
            member_note = (
                f"family {key}: split {len(subgroups)} ways by {reason} ({summary}); {detail}"
            )
            families.append(
                Family(
                    name=family_name(source, key if index == keeper else source.name),
                    type_source=source,
                    instances=tuple(group),
                    note=member_note,
                )
            )
    return _uniquify(families)


def _uniquify(families: list[Family]) -> list[Family]:
    """Rename families that would emit the same type name.

    Every family becomes one C typedef, so two families sharing a name is a
    redefinition the compiler rejects -- and the build breaks in the user's
    project, naming neither peripheral. Names are compared case-insensitively
    because the writers lowercase them into the type spelling.

    A collision falls back to the root instance's own name, then to a numeric
    suffix, and the family records what happened so the header says why.
    """
    taken: set[str] = set()
    result: list[Family] = []
    for family in families:
        name = family.name
        if name.lower() in taken:
            candidate = family.type_source.name
            if candidate.lower() in taken:
                index = 2
                while f"{name}_{index}".lower() in taken:
                    index += 1
                candidate = f"{name}_{index}"
            note = f"renamed from {name}: another peripheral group already emits that type"
            family = Family(
                name=candidate,
                type_source=family.type_source,
                instances=family.instances,
                note=f"{family.note}; {note}" if family.note else note,
            )
            name = candidate
        taken.add(name.lower())
        result.append(family)
    return result
