"""Nested arrays retain their own strides in both units and bytes."""

from regforge.geometry import cluster_element_units, cluster_span_bytes, cluster_span_units
from regforge.ir import Cluster, Dim, Register


def test_inner_and_outer_arrays_count_their_final_element_once():
    r = Register("CTRL", 1, size=16, dim=Dim(2, 2))
    inner = Cluster("SUB", 2, registers=[r], dim=Dim(3, 6))
    outer = Cluster("CH", 16, clusters=[inner], dim=Dim(2, 32))
    assert cluster_element_units(outer, 16) == 18
    assert cluster_span_units(outer, 16) == 50
    assert cluster_span_bytes(outer, 16) == 100
