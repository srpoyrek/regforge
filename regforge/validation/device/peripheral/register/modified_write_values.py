"""The rules of a write behaviour: what a write does, and the access it is written beside."""

from __future__ import annotations

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import Access, ModifiedWriteValues


class ModifiedWriteValuesValidation(Rule):
    """What a write does to a register or field, as the rules see it."""

    def __init__(self, value: ModifiedWriteValues, access: Access | None, where: str) -> None:
        self.value = value
        self.access = access
        self.where = where

    def findings(self) -> list[Finding]:
        """A write behaviour beside an access that cannot write."""
        access = self.access or Access.READ_WRITE
        if access.can_write:
            return []
        return [
            Finding(
                Severity.WARNING,
                f"{self.where}: modifiedWriteValues {self.value.value} describes a write, "
                f"but access is {access.value}",
            )
        ]
