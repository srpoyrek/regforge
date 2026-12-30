"""Interrupts inherited by peripheral instances."""

from __future__ import annotations

from regforge.diagnostics import Finding, Severity
from regforge.ir import Device


def check_derived_interrupts(device: Device) -> list[Finding]:
    """Flag interrupt mistakes on ``derivedFrom`` peripherals."""
    findings: list[Finding] = []
    by_name = {peripheral.name: peripheral for peripheral in device.peripherals}
    for peripheral in device.peripherals:
        if peripheral.derived_from is None:
            continue
        base = by_name.get(peripheral.derived_from)
        if base is None or not base.interrupts:
            continue
        if not peripheral.interrupts:
            vectors = ", ".join(str(interrupt.value) for interrupt in base.interrupts)
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{peripheral.name}: derivedFrom '{base.name}' but declares no "
                    f"interrupt of its own; per SVD spec it would inherit the base's "
                    f"vector(s) ({vectors}) -- two peripherals on one vector. regforge "
                    f"treats interrupts as per-instance and does not inherit, so "
                    f"{peripheral.name} has no vector; declare its own <interrupt>.",
                )
            )
            continue
        base_values = {interrupt.value for interrupt in base.interrupts}
        for interrupt in peripheral.interrupts:
            if interrupt.value in base_values:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{peripheral.name}: interrupt '{interrupt.name}' uses vector "
                        f"{interrupt.value}, identical to its base '{base.name}' -- a "
                        f"derived instance almost always needs its own vector "
                        f"(likely a copy-paste).",
                    )
                )
    return findings
