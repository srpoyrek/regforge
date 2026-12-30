"""The rules of an access: what a field can do against what its register allows."""

from __future__ import annotations

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import Access


class AccessValidation(Rule):
    """The access of a field, as the rules see it, beside the access of its register."""

    def __init__(self, access: Access | None, within: Access | None, where: str) -> None:
        self.access = access
        self.within = within
        self.where = where

    def findings(self) -> list[Finding]:
        """An access that goes beyond the one it sits within."""
        access, within = self.access, self.within
        if access is None or within is None:
            return []
        if (access.can_write and not within.can_write) or (access.can_read and not within.can_read):
            return [
                Finding(
                    Severity.WARNING,
                    f"{self.where}: access is {access.value}, but its register is {within.value}",
                )
            ]
        return []
