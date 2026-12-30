"""Device-wide IRQ numbers and shared vectors."""

from __future__ import annotations

from regforge.ir import Device, Interrupt


def all_interrupts(device: Device) -> list[Interrupt]:
    """Every distinct interrupt across the device, sorted by vector number."""
    by_name: dict[str, Interrupt] = {}
    for peripheral in device.peripherals:
        for interrupt in peripheral.interrupts:
            by_name.setdefault(interrupt.name, interrupt)
    return sorted(by_name.values(), key=lambda i: (i.value, i.name))


def shared_vectors(device: Device) -> dict[int, list[str]]:
    """Vector value -> peripheral names sharing it, for values used by >1 peripheral."""
    by_value: dict[int, list[str]] = {}
    for peripheral in device.peripherals:
        for interrupt in peripheral.interrupts:
            names = by_value.setdefault(interrupt.value, [])
            if peripheral.name not in names:
                names.append(peripheral.name)
    return {value: names for value, names in by_value.items() if len(names) > 1}
