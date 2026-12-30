"""Hardware layout signatures and the first differing member."""

from __future__ import annotations

from regforge.ir import AlternateSet, Cluster, Peripheral, Register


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
    """Describe a cluster and all its nested members in offset order."""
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
