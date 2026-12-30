"""Access permissions and read/write behavior shared by registers and fields."""

from __future__ import annotations

from typing import TYPE_CHECKING

from regforge.ir.device.access import Access

if TYPE_CHECKING:
    from regforge.ir import ModifiedWriteValues, ReadAction, WriteConstraint


class AccessBehavior:
    """Interpret the access settings declared on one register or field."""

    access: Access | None
    read_action: ReadAction | None
    modified_write_values: ModifiedWriteValues | None
    write_constraint: WriteConstraint | None

    @property
    def effective_access(self) -> Access:
        """Unspecified access defaults to read-write."""
        return self.access or Access.READ_WRITE

    @property
    def is_readable(self) -> bool:
        return self.effective_access.can_read

    @property
    def is_writable(self) -> bool:
        return self.effective_access.can_write

    @property
    def is_write_once(self) -> bool:
        return self.effective_access.is_write_once

    @property
    def has_read_side_effect(self) -> bool:
        return self.read_action is not None

    @property
    def is_safe_to_read(self) -> bool:
        """Whether this element allows inspection without a declared read action."""
        return self.is_readable and not self.has_read_side_effect

    @property
    def needs_direct_write(self) -> bool:
        """Per-bit write actions can change unrelated flags during read-modify-write."""
        return self.modified_write_values is not None and self.modified_write_values.acts_per_bit
