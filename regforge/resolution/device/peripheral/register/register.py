"""Register checks and comparisons between sibling fields."""

from __future__ import annotations

from itertools import combinations

from regforge.finding import Finding
from regforge.ir import Register
from regforge.resolution.base import Resolution

from ..array_group import check_groups
from .access_behavior import access_rules
from .data_type import DataTypeResolution
from .field.field import FieldResolution


class RegisterResolution(Resolution):
    """Check one register at its full hardware path."""

    def __init__(self, register: Register, where: str) -> None:
        self.register = register
        self.where = where

    def findings(self) -> list[Finding]:
        register = self.register
        findings = check_groups(register.fields, self.where)
        width = register.size
        if width is None:
            return findings
        for rule in access_rules(register, width, self.where, has_fields=bool(register.fields)):
            findings += rule.findings()
        if register.data_type is not None:
            findings += DataTypeResolution(register.data_type, width, self.where).findings()
        fields = [
            FieldResolution(field, width, self.where, register.access) for field in register.fields
        ]
        findings += FieldResolution.check_all(fields)
        for first, second in combinations(fields, 2):
            findings += first.compare(second)
        return findings
