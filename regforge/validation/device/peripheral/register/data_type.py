"""The rules of a data type: the integer a register is meant to be read as, and its size."""

from __future__ import annotations

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import DataType


class DataTypeValidation(Rule):
    """The data type of a register, as the rules see it, beside the register's size."""

    def __init__(self, data_type: DataType, size: int | None, where: str) -> None:
        self.data_type = data_type
        self.size = size
        self.where = where

    def findings(self) -> list[Finding]:
        """A data type whose width is not the register's."""
        if self.data_type.is_pointer or self.size is None or self.data_type.bits == self.size:
            return []
        return [
            Finding(
                Severity.WARNING,
                f"{self.where}: dataType {self.data_type.value} is {self.data_type.bits} bits "
                f"wide, but the register is {self.size} bits",
            )
        ]
