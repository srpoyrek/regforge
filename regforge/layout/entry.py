"""A slot in a padded memory layout."""

from __future__ import annotations

from dataclasses import dataclass, field

from regforge.ir import Cluster, Register


@dataclass
class LayoutEntry:
    """One slot in a register block: a register, a cluster, a reserved gap, or a buffer window."""

    offset: int
    register: Register | None
    gap_bytes: int = 0
    buffer: bool = False
    cluster: Cluster | None = None
    element_bytes: int = 0
    size_bytes: int = 0
    count: int = 1
    name: str | None = None
    index: int | None = None
    members: list[LayoutEntry] = field(default_factory=list)
    views: tuple[Register, ...] = ()
    view_names: tuple[str, ...] = ()
    union: str | None = None

    @property
    def is_reserved(self) -> bool:
        """Whether this slot is reserved padding rather than a member or a window."""
        return self.register is None and self.cluster is None and not self.buffer and not self.views

    @property
    def label(self) -> str:
        """What to call the slot in a message: the member name, or what it holds."""
        if self.register is not None:
            return self.name or self.register.name
        if self.views:
            return self.name or self.union or ""
        if self.cluster is not None:
            return self.cluster.name
        return "buffer" if self.buffer else "reserved"
