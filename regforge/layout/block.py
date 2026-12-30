"""Order, pad and align peripheral and cluster members."""

from __future__ import annotations

from regforge.geometry import element_bytes, units_to_bytes
from regforge.ir import AddressBlock, AlternateSet, Cluster, Peripheral

from .entry import LayoutEntry
from .error import LayoutError
from .slots import register_slots, union_slots


def _end(entries: list[LayoutEntry]) -> int:
    return entries[-1].offset + entries[-1].size_bytes if entries else 0


def _alignment_bytes(entries: list[LayoutEntry]) -> int:
    """The natural alignment of a struct holding ``entries``: its widest register, at most 8."""
    widest = 1
    for slot in entries:
        if slot.register is not None:
            widest = max(widest, min(element_bytes(slot.register), 8))
        for view in slot.views:
            widest = max(widest, min(element_bytes(view), 8))
        if slot.members:
            widest = max(widest, _alignment_bytes(slot.members))
    return widest


def _cluster_slot(where: str, cluster: Cluster, address_unit_bits: int) -> LayoutEntry:
    members = cluster_layout(cluster, address_unit_bits, where)
    element = _end(members)
    if cluster.dim is None:
        # A struct is never smaller than a multiple of its alignment, so a single
        # cluster whose last register ends mid-word occupies the padded size in
        # its parent; the writer asserts sizeof against exactly this number.
        alignment = _alignment_bytes(members)
        element = -(-element // alignment) * alignment
    count = cluster.dim.length if cluster.dim is not None else 1
    return LayoutEntry(
        offset=units_to_bytes(cluster.address_offset, address_unit_bits),
        register=None,
        cluster=cluster,
        element_bytes=element,
        size_bytes=element * count,
        count=count,
        members=members,
    )


def _block_layout(
    where: str,
    sets: list[AlternateSet],
    clusters: list[Cluster],
    buffers: list[AddressBlock],
    address_unit_bits: int,
    pad_to_bytes: int | None,
) -> list[LayoutEntry]:
    slots: list[LayoutEntry] = []
    # A word with several views becomes one union slot; every other register is a slot
    # of its own. The union's siblings are the names of every other member of the block.
    for alternate_set in sets:
        if not alternate_set.is_alternate:
            slots += register_slots(where, alternate_set.primary, address_unit_bits)
            continue
        siblings = {
            view.name for other in sets if other is not alternate_set for view in other.views
        } | {cluster.name for cluster in clusters}
        slots += union_slots(where, list(alternate_set.views), address_unit_bits, siblings)
    slots += [_cluster_slot(where, cluster, address_unit_bits) for cluster in clusters]
    for block in buffers:
        size = units_to_bytes(block.size, address_unit_bits)
        slots.append(
            LayoutEntry(
                offset=units_to_bytes(block.offset, address_unit_bits),
                register=None,
                gap_bytes=size,
                buffer=True,
                size_bytes=size,
            )
        )

    entries: list[LayoutEntry] = []
    cursor = 0
    # Sort on the offset alone: two slots at one offset must not fall through to
    # comparing the entries themselves, which are not orderable.
    for slot in sorted(slots, key=lambda entry: entry.offset):
        if slot.offset < cursor:
            if slot.register is not None:
                what = f"{where}.{slot.label}: register"
            elif slot.views:
                what = f"{where}.{slot.label}: union"
            elif slot.cluster is not None:
                what = f"{where}.{slot.label}: cluster"
            else:
                what = f"{where}: buffer addressBlock"
            raise LayoutError(
                f"{what} at offset 0x{slot.offset:X} overlaps the preceding member "
                "(add <alternateRegister> if these are views of one register)"
            )
        if slot.offset > cursor:
            gap = slot.offset - cursor
            entries.append(LayoutEntry(offset=cursor, register=None, gap_bytes=gap, size_bytes=gap))
        entries.append(slot)
        cursor = slot.offset + slot.size_bytes
    if pad_to_bytes is not None and pad_to_bytes > cursor:
        gap = pad_to_bytes - cursor
        entries.append(LayoutEntry(offset=cursor, register=None, gap_bytes=gap, size_bytes=gap))
    return entries


def cluster_layout(cluster: Cluster, address_unit_bits: int, where: str = "") -> list[LayoutEntry]:
    """One cluster element's members, in offset order with padding."""
    path = f"{where}.{cluster.name}" if where else cluster.name
    if not cluster.registers and not cluster.clusters:
        raise LayoutError(
            f"{path}: cluster has no registers (a cluster derivedFrom is not resolved yet)"
        )
    members = _block_layout(
        path, cluster.alternate_sets, cluster.clusters, [], address_unit_bits, None
    )
    if cluster.dim is not None:
        natural = _end(members)
        stride = units_to_bytes(cluster.dim.stride, address_unit_bits)
        if stride < natural:
            raise LayoutError(
                f"{path}[{cluster.dim.length}]: stride 0x{stride:X} is smaller than the "
                f"cluster's contents (0x{natural:X}) -- the elements overlap"
            )
        if stride > natural:
            gap = stride - natural
            members.append(
                LayoutEntry(offset=natural, register=None, gap_bytes=gap, size_bytes=gap)
            )
    return members


def cluster_element_bytes(cluster: Cluster, address_unit_bits: int, where: str = "") -> int:
    """Size in bytes of one element of ``cluster``: its contents, padded to the stride."""
    return _end(cluster_layout(cluster, address_unit_bits, where))


def peripheral_layout(
    peripheral: Peripheral, address_unit_bits: int, pad_to_bytes: int | None = None
) -> list[LayoutEntry]:
    """Order a peripheral's registers, clusters and buffer windows into slots, by offset."""
    buffers = [block for block in peripheral.address_blocks if block.is_buffer]
    return _block_layout(
        peripheral.name,
        peripheral.alternate_sets,
        peripheral.clusters,
        buffers,
        address_unit_bits,
        pad_to_bytes,
    )
