"""The rules of one enumerated set: its entries together, and how it compares with another set."""

from __future__ import annotations

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import Access, EnumeratedValue, EnumSet
from regforge.naming import EnumSetNaming
from regforge.validation.device.peripheral.register.field.enum_set.enum_usage import (
    EnumUsageValidation,
)
from regforge.validation.device.peripheral.register.field.enum_set.enumerated_value import (
    EnumeratedValueValidation,
)


class EnumSetValidation(Rule):
    """One enumerated set of a field, as the rules see it."""

    def __init__(
        self, enum_set: EnumSet, width: int, where: str, access: Access | None = None
    ) -> None:
        self.enum_set = enum_set
        self.width = width
        self.where = where
        self.access = access
        self.label = EnumSetNaming.label(enum_set)

    def _value(self, entry: EnumeratedValue) -> EnumeratedValueValidation:
        return EnumeratedValueValidation(entry, self.width, self.where)

    def usage(self) -> EnumUsageValidation:
        """The direction the set describes, to compare with another set's."""
        return EnumUsageValidation(self.enum_set.usage, self.label, self.where)

    def catch_alls(self) -> list[Finding]:
        """More than one entry naming the rest."""
        names = [entry.name for entry in self.enum_set.defaults]
        if len(names) < 2:
            return []
        return [
            Finding(
                Severity.WARNING,
                f"{self.where}: {len(names)} catch-all entries ({', '.join(names)}); "
                "only one can name the rest",
            )
        ]

    def names(self) -> list[Finding]:
        """A name used by more than one entry, one finding per name; placeholders may repeat."""
        findings = []
        for name, entries in self.enum_set.by_name().items():
            if len(entries) > 1 and not self._value(entries[0]).is_placeholder():
                shown = ", ".join(entry.label(self.width) for entry in entries)
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{self.where}: the name {name} is used by {len(entries)} entries "
                        f"({shown})",
                    )
                )
        return findings

    def collisions(self) -> list[Finding]:
        """Entries that name one number, found in declaration order."""
        entries = self.enum_set.explicit_values
        buckets: dict[int, list[int]] = {}
        for index, entry in enumerate(entries):
            if entry.value is not None and not entry.dont_care:
                buckets.setdefault(entry.value, []).append(index)
        pairs: set[tuple[int, int]] = set()
        for indexes in buckets.values():
            pairs.update((a, b) for i, a in enumerate(indexes) for b in indexes[i + 1 :])
        for index, entry in enumerate(entries):
            if entry.dont_care:
                pairs.update(
                    (min(index, other), max(index, other))
                    for other in range(len(entries))
                    if other != index
                )
        findings: list[Finding] = []
        for first, second in sorted(pairs):
            findings += self._value(entries[first]).compare(self._value(entries[second]))
        return findings

    def findings(self) -> list[Finding]:
        """What is wrong with the set: its entries one by one, then together."""
        findings: list[Finding] = []
        for entry in self.enum_set.values:
            findings += self._value(entry).findings()
        findings += self.catch_alls() + self.names() + self.collisions()
        return findings + self.usage().against(self.access)

    def compare(self, other: EnumSetValidation) -> list[Finding]:
        """Cross-verify this set with another of the same field: the directions both describe."""
        return self.usage().compare(other.usage())
