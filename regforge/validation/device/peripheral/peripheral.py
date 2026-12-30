"""Inherited peripherals and compatible layouts."""

from __future__ import annotations

from regforge.diagnostics import Finding, Severity
from regforge.families import first_divergence, layout_signature
from regforge.ir import Device


def check_derived_chains(device: Device) -> list[Finding]:
    """Flag ``derivedFrom`` chains deeper than one level."""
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


def check_group_divergence(device: Device) -> list[Finding]:
    """Warn when a ``groupName`` covers peripherals with different layouts."""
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
