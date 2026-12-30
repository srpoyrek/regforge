"""Shared widths and link targets for one HTML document."""

from __future__ import annotations

from dataclasses import dataclass, field

from regforge.ir import Device, Peripheral, Register
from regforge.writers.html.device.peripheral.placement import placed_registers
from regforge.writers.html.naming import HtmlNaming
from regforge.writers.html.wording import hex_digits


@dataclass(frozen=True)
class DeviceFacts:
    """Address widths and stable link targets computed once before rendering the device."""

    bus_width: int
    address_digits: int
    offset_digits: int
    targets: dict[int, str] = field(default_factory=dict, repr=False, compare=False)

    def target(self, element: Peripheral | Register, *parts: str) -> str:
        """Return the link for this object, even if a different declaration has the same path."""
        return self.targets.get(id(element)) or HtmlNaming.anchor(*parts)

    @classmethod
    def of(cls, device: Device) -> DeviceFacts:
        """The facts of ``device``."""
        largest = 0
        names = HtmlNaming()
        for peripheral in device.peripherals:
            names.assign(peripheral, peripheral.name)
            for placed in placed_registers(peripheral):
                names.assign(placed.register, peripheral.name, placed.path)
                largest = max(largest, placed.offset)
            for block in peripheral.address_blocks:
                largest = max(largest, block.offset, block.size)
        return cls(
            bus_width=device.bus_width,
            address_digits=hex_digits(device.bus_width),
            offset_digits=hex_digits(largest.bit_length()),
            targets=names.targets,
        )
