"""Check names within their containing hardware scope."""

from __future__ import annotations

from regforge.diagnostics import Finding, Severity
from regforge.ir import Cluster, Device, Peripheral, Register
from regforge.naming import Identifier, NameScope
from regforge.traversal import walk_blocks


def check_names(device: Device) -> list[Finding]:
    """Report duplicate final names within the device and each peripheral or cluster."""
    findings: list[Finding] = []

    def check(parent: Device | Peripheral | Cluster, path: str) -> None:
        members: list[Peripheral | Register | Cluster]
        if isinstance(parent, Device):
            members = list(parent.peripherals)
            unit = "base addresses"
        else:
            members = [*parent.registers, *parent.clusters]
            unit = "offsets"
        locations = (
            (
                member.name,
                member.base_address if isinstance(member, Peripheral) else member.address_offset,
            )
            for member in members
        )
        for name, first, position in NameScope.duplicates(locations):
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{Identifier((path, name))}: duplicate name at {unit} "
                    f"{first:#x} and {position:#x}",
                )
            )

    check(device, device.name)
    for peripheral in device.peripherals:
        for site in walk_blocks(peripheral):
            check(site.owner, site.path)
    return findings
