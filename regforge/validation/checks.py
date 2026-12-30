"""Run all device checks in diagnostic order."""

from __future__ import annotations

from regforge.diagnostics import Finding
from regforge.ir import Device
from regforge.validation.device.device import check_address_math
from regforge.validation.device.peripheral.address_block import (
    check_address_blocks,
    check_peripheral_overlap,
    check_unowned_gaps,
)
from regforge.validation.device.peripheral.alternate_set import check_alternate_registers
from regforge.validation.device.peripheral.interrupt import check_derived_interrupts
from regforge.validation.device.peripheral.peripheral import (
    check_derived_chains,
    check_group_divergence,
)
from regforge.validation.names import check_names

from .collector import collect


def check_element_rules(device: Device) -> list[Finding]:
    """Collect array, register and field diagnostics for the complete device."""
    return collect(device)


ALL_CHECKS = (
    check_address_math,
    check_address_blocks,
    check_unowned_gaps,
    check_peripheral_overlap,
    check_derived_chains,
    check_derived_interrupts,
    check_group_divergence,
    check_alternate_registers,
    check_names,
    check_element_rules,
)


def run_checks(device: Device) -> list[Finding]:
    """Run every consistency check over ``device`` and return all findings."""
    findings: list[Finding] = []
    for check in ALL_CHECKS:
        findings.extend(check(device))
    return findings
