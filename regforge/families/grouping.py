"""Partition related peripherals by layout and requested type names."""

from __future__ import annotations

from collections.abc import Callable

from regforge.ir import Cluster, Device, Peripheral
from regforge.naming import FamilyNaming, NameScope

from .family import Family
from .signature import first_divergence, layout_signature

family_name = FamilyNaming.requested


def cluster_type_names(
    clusters: list[Cluster], type_key: Callable[[str], str] = str.lower
) -> tuple:
    """The requested nested types in the same offset order as the layout signature."""
    return tuple(
        (type_key(c.header_struct_name or c.name), cluster_type_names(c.clusters, type_key))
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


def group_families(device: Device, *, type_key: Callable[[str], str] = str.lower) -> list[Family]:
    """Group by root label, then split by layout and requested type names."""
    by_name = {peripheral.name: peripheral for peripheral in device.peripherals}

    groups: dict[str, list[Peripheral]] = {}
    for peripheral in device.peripherals:
        groups.setdefault(FamilyNaming.key(peripheral, by_name), []).append(peripheral)

    families: list[Family] = []
    for key, members in groups.items():
        buckets: dict[tuple, list[Peripheral]] = {}
        for member in members:
            signature = (
                layout_signature(member),
                member.header_struct_name or None,
                cluster_type_names(member.clusters, type_key),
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
        keeper = FamilyNaming.keeper(subgroups, key)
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
    return _uniquify(families, type_key)


def _uniquify(families: list[Family], type_key: Callable[[str], str]) -> list[Family]:
    """Resolve family conflicts once before allocating instance aliases."""
    scope = NameScope(key=type_key)
    result: list[Family] = []
    for family in families:
        name = family.name
        if not scope.claim(name):
            candidate = family.type_source.name
            if not scope.claim(candidate):
                candidate = scope.allocate(name)
            note = f"renamed from {name}: another peripheral group already emits that type"
            family = Family(
                name=candidate,
                type_source=family.type_source,
                instances=family.instances,
                note=f"{family.note}; {note}" if family.note else note,
            )
        result.append(family)
    return result
