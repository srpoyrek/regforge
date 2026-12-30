"""Check the write constraint of a register or field against its effective settings."""

from __future__ import annotations

from regforge.finding import Finding, Severity
from regforge.ir import Access, EnumSet, WriteConstraint
from regforge.resolution.base import Resolution


class WriteConstraintResolution(Resolution):
    """Check one constraint after defaults and enumerated sets have been resolved."""

    def __init__(
        self,
        constraint: WriteConstraint,
        access: Access | None,
        width: int,
        where: str,
        *,
        write_set: EnumSet | None = None,
        has_fields: bool = False,
    ) -> None:
        self.constraint = constraint
        self.access = access
        self.width = width
        self.where = where
        self.write_set = write_set
        self.has_fields = has_fields

    def _error(self) -> str | None:
        """Check the choice of constraint and the inclusive bounds of a range."""
        rule = self.constraint
        low, high = rule.minimum, rule.maximum
        has_bound = low is not None or high is not None
        choices = (
            rule.write_as_read is not None,
            rule.use_enumerated_values is not None,
            has_bound,
        )
        if sum(choices) != 1:
            return "expected exactly one of writeAsRead, useEnumeratedValues or range"
        if not has_bound:
            return None
        if low is None or high is None:
            return "range requires both minimum and maximum"
        if low > high:
            return f"minimum {low} exceeds maximum {high}"
        if low < 0 or high.bit_length() > self.width:
            return f"range {low}..{high} does not fit in {self.width} bits"
        return None

    def _warning(self) -> str | None:
        """Check whether the access and available write values allow the stated operation."""
        rule = self.constraint
        if rule.is_unconstrained:
            return None
        access = self.access or Access.READ_WRITE
        if not access.can_write:
            return f"restricts writes, but access is {access.value}"
        if rule.write_as_read and not access.can_read:
            return f"writeAsRead requires a read, but access is {access.value}"
        # A register supplies a default. Each field selects its own write set after overrides.
        if rule.use_enumerated_values and not self.has_fields:
            if self.write_set is None or not self.write_set.explicit_values:
                return "useEnumeratedValues requires an explicit value in a write or read-write set"
        return None

    def findings(self) -> list[Finding]:
        """Report malformed constraints as errors and incompatible settings as warnings."""
        prefix = f"{self.where}: writeConstraint "
        error = self._error()
        if error:
            return [Finding(Severity.ERROR, prefix + error)]
        warning = self._warning()
        if warning:
            return [Finding(Severity.WARNING, prefix + warning)]
        return []
