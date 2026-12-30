"""Collect array and register diagnostics for a device in declaration order."""

from __future__ import annotations

from regforge.diagnostics import Finding
from regforge.ir import Device
from regforge.traversal import walk_blocks, walk_registers
from regforge.validation.device.peripheral.array_group import check_groups
from regforge.validation.device.peripheral.register.register import RegisterValidation


def collect(device: Device) -> list[Finding]:
    """Check each block's arrays before the registers and their fields."""
    findings = check_groups(device.peripherals, device.name)
    for peripheral in device.peripherals:
        for block in walk_blocks(peripheral):
            findings += check_groups(block.owner.registers, block.path)
            findings += check_groups(block.owner.clusters, block.path)
        for site in walk_registers(peripheral):
            findings += RegisterValidation(site.register, site.path).findings()
    return findings
