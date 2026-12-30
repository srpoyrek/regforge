"""Raw spans of nested blocks before storage padding or alignment."""

from __future__ import annotations

from regforge.geometry.units import units_to_bytes
from regforge.ir import Cluster, Peripheral

from ..register.register import register_span_bytes, register_span_units


def block_end(block: Cluster | Peripheral, unit_bits: int, *, in_bytes: bool) -> int:
    """Exclusive end of the last register or nested cluster, relative to the block."""

    def distance(offset: int) -> int:
        return units_to_bytes(offset, unit_bits) if in_bytes else offset

    register_span = register_span_bytes if in_bytes else register_span_units
    end = 0
    for register in block.registers:
        end = max(end, distance(register.address_offset) + register_span(register, unit_bits))
    for cluster in block.clusters:
        span = _cluster_span(cluster, unit_bits, in_bytes=in_bytes)
        end = max(end, distance(cluster.address_offset) + span)
    return end


def _cluster_span(cluster: Cluster, unit_bits: int, *, in_bytes: bool) -> int:
    span = block_end(cluster, unit_bits, in_bytes=in_bytes)
    if cluster.dim is None:
        return span
    if in_bytes:
        return units_to_bytes(cluster.dim.last_offset, unit_bits) + span
    return cluster.dim.extent(span)


def cluster_element_units(cluster: Cluster, address_unit_bits: int) -> int:
    """Address units occupied by the contents of one cluster element."""
    return block_end(cluster, address_unit_bits, in_bytes=False)


def cluster_span_units(cluster: Cluster, address_unit_bits: int) -> int:
    return _cluster_span(cluster, address_unit_bits, in_bytes=False)


def cluster_span_bytes(cluster: Cluster, address_unit_bits: int) -> int:
    return _cluster_span(cluster, address_unit_bits, in_bytes=True)
