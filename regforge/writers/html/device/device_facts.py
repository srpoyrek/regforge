"""Shared widths and link targets for one HTML document."""

from __future__ import annotations

from dataclasses import dataclass, field

from regforge.ir import Device, Peripheral, Register
from regforge.writers.html.device.peripheral.placement import placed_registers
from regforge.writers.html.wording import anchor, hex_digits


@dataclass(frozen=True)
class DeviceFacts:
    """Address widths and stable link targets computed once before rendering the device."""

    bus_width: int
    address_digits: int
    offset_digits: int
    targets: dict[int, str] = field(default_factory=dict, repr=False, compare=False)

    def target(self, element: Peripheral | Register, *parts: str) -> str:
        """Return the link for this object, even if a different declaration has the same path."""
        return self.targets.get(id(element)) or anchor(*parts)

    @classmethod
    def of(cls, device: Device) -> DeviceFacts:
        """The facts of ``device``."""
        largest = 0
        targets: dict[int, str] = {}
        used: set[str] = set()
        counts: dict[str, int] = {}

        def assign(element: Peripheral | Register, path: str) -> None:
            number = counts.get(path, 0) + 1
            candidate = path if number == 1 else f"{path}:{number}"
            while candidate in used:
                number += 1
                candidate = f"{path}:{number}"
            counts[path] = number
            used.add(candidate)
            targets[id(element)] = candidate

        for peripheral in device.peripherals:
            assign(peripheral, anchor(peripheral.name))
            for placed in placed_registers(peripheral):
                assign(placed.register, anchor(peripheral.name, placed.path))
                largest = max(largest, placed.offset)
            for block in peripheral.address_blocks:
                largest = max(largest, block.offset, block.size)
        return cls(
            bus_width=device.bus_width,
            address_digits=hex_digits(device.bus_width),
            offset_digits=hex_digits(largest.bit_length()),
            targets=targets,
        )
