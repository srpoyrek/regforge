"""The rules of a read action: what a read does, and the access it is written beside."""

from __future__ import annotations

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import Access, ReadAction


class ReadActionValidation(Rule):
    """What a read does to a register or field besides returning its value, as the rules see it."""

    def __init__(self, value: ReadAction, access: Access | None, where: str) -> None:
        self.value = value
        self.access = access
        self.where = where

    def findings(self) -> list[Finding]:
        """A read action beside an access that cannot read."""
        access = self.access or Access.READ_WRITE
        if access.can_read:
            return []
        return [
            Finding(
                Severity.WARNING,
                f"{self.where}: readAction {self.value.value} describes a read, "
                f"but access is {access.value}",
            )
        ]
