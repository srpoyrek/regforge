"""Expand nested clusters at the declared address increments."""

from __future__ import annotations

import copy

from regforge.diagnostics import Finding
from regforge.ir import (
    Cluster,
    DimOrigin,
)
from regforge.naming import (
    ClusterNaming,
    DimNaming,
    Identifier,
)
from regforge.resolution.device.peripheral.dim import DimResolution, _keep_as_array, _keep_one

from ..register.register import _expand_registers


def _expand_clusters(clusters: list[Cluster], where: str, findings: list[Finding]) -> list[Cluster]:
    """The cluster list with every ``%s`` template replaced by its copies, recursively."""
    expanded: list[Cluster] = []
    for declaration, cluster in enumerate(clusters):
        path = str(Identifier((where, cluster.name)))
        cluster.alternate_sets = _expand_registers(cluster.alternate_sets, path, findings)
        cluster.clusters = _expand_clusters(cluster.clusters, path, findings)
        if cluster.dim is None or cluster.dim.array:
            expanded.append(cluster)
            continue
        rule = DimResolution(cluster.dim, cluster.name, path)
        findings += rule.findings()
        plan = rule.labels
        if rule.keep_array:
            _keep_as_array(cluster)
            expanded.append(cluster)
        elif plan is None:
            _keep_one(cluster, cluster.name)
            expanded.append(cluster)
        elif not plan:
            continue
        else:
            pattern = rule.pattern
            # The copies share one struct type: the vendor's headerStructName,
            # else its dimName, else the pattern's stem.
            type_name = ClusterNaming.request(cluster.header_struct_name, cluster.dim.name, pattern)
            for index, label in enumerate(plan):
                clone = copy.deepcopy(cluster)
                clone.dim = None
                clone.expanded_from = cluster.name
                clone.origin = DimOrigin(cluster.name, cluster.dim, index, label, declaration)
                clone.name = DimNaming.expand(pattern, label)
                clone.address_offset = cluster.address_offset + clone.origin.offset
                clone.header_struct_name = type_name
                expanded.append(clone)
    return expanded
