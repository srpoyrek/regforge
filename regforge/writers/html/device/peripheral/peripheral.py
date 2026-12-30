"""The HTML block of one peripheral."""

from __future__ import annotations

from markupsafe import Markup

from regforge.ir import Peripheral, walk_clusters
from regforge.writers.html.context import ElementHtml, RenderContext
from regforge.writers.html.device.device_facts import DeviceFacts
from regforge.writers.html.device.peripheral.address_block import AddressBlockHtml
from regforge.writers.html.device.peripheral.array_group import ArrayGroupHtml
from regforge.writers.html.device.peripheral.dim import DimHtml
from regforge.writers.html.device.peripheral.interrupt import InterruptHtml
from regforge.writers.html.device.peripheral.placement import placed_registers
from regforge.writers.html.device.peripheral.register.register import RegisterHtml
from regforge.writers.html.wording import anchor, hex_, short


class PeripheralHtml(ElementHtml):
    """Renders one :class:`~regforge.ir.Peripheral` and, by calls to its children, all it holds."""

    def __init__(self, context: RenderContext) -> None:
        super().__init__(context)
        self._arrays = ArrayGroupHtml(context)
        self._block = AddressBlockHtml(context)
        self._dim = DimHtml()
        self._interrupt = InterruptHtml(context)
        self._register = RegisterHtml(context)

    def affix_note(self, peripheral: Peripheral) -> str | None:
        """What the peripheral puts around its register names, or ``None`` when nothing."""
        before, after = peripheral.prepend_to_name, peripheral.append_to_name
        if before and after:
            return f"Register names carry {before}…{after}"
        if before:
            return f"Register names start with {before}"
        if after:
            return f"Register names end with {after}"
        return None

    def render(self, peripheral: Peripheral, facts: DeviceFacts) -> Markup:
        """The peripheral's section: facts, blocks, interrupts, register table and registers."""
        placed = placed_registers(peripheral)
        arrays = self._arrays.rows(peripheral.clusters)
        arrays += self._arrays.rows(peripheral.registers, peripheral.name, facts=facts)
        for path, cluster in walk_clusters(peripheral.clusters, peripheral.name):
            prefix = path[len(peripheral.name) + 1 :] + "."
            arrays += self._arrays.rows(cluster.clusters, peripheral.name, prefix)
            arrays += self._arrays.rows(cluster.registers, peripheral.name, prefix, facts=facts)
        return self._fill(
            "peripheral.html.j2",
            anchor=facts.target(peripheral, peripheral.name),
            name=peripheral.name,
            base=hex_(peripheral.base_address, facts.address_digits),
            group=peripheral.group_name,
            affix_note=self.affix_note(peripheral),
            derived_from=peripheral.derived_from,
            derived_anchor=anchor(peripheral.derived_from or ""),
            array_note=self._dim.note(peripheral, "units"),
            description=peripheral.description,
            blocks=[self._block.render(b, facts) for b in peripheral.address_blocks],
            interrupts=[self._interrupt.render(i) for i in peripheral.interrupts],
            arrays=arrays,
            summary=[self._register.row(peripheral, p, facts) for p in placed],
            registers=[self._register.render(peripheral, p, facts) for p in placed],
        )

    def row(self, peripheral: Peripheral, facts: DeviceFacts) -> Markup:
        """The peripheral's line in the device's table of contents."""
        return self._fill(
            "peripheral_row.html.j2",
            anchor=facts.target(peripheral, peripheral.name),
            name=peripheral.name,
            base=hex_(peripheral.base_address, facts.address_digits),
            interrupts=", ".join(i.name for i in peripheral.interrupts),
            summary=short(peripheral.description),
        )
