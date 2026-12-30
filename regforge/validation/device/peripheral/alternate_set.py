"""Consistency checks across alternate views."""

from __future__ import annotations

from regforge.diagnostics import Finding, Severity
from regforge.ir import Device
from regforge.naming import union_naming
from regforge.traversal import walk_blocks


def check_alternate_registers(device: Device) -> list[Finding]:
    """Declared views of one register must agree where a register has one truth."""
    findings: list[Finding] = []
    for peripheral in device.peripherals:
        for site in walk_blocks(peripheral):
            where = site.path
            sets, clusters = site.owner.alternate_sets, site.owner.clusters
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
