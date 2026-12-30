"""The rules of one field of a register: where it sits, and how it compares with another field."""

from __future__ import annotations

from collections.abc import Sequence

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import Access, EnumUsage, Field
from regforge.naming import FieldNaming, Identifier
from regforge.validation.collision import CollisionValidation
from regforge.validation.device.access import AccessValidation
from regforge.validation.device.peripheral.register.access_behavior import access_rules
from regforge.validation.device.peripheral.register.bit import BitValidation
from regforge.validation.device.peripheral.register.field.enum_set.enum_set import EnumSetValidation


class FieldValidation(CollisionValidation):
    """One field of a register, as the rules see it."""

    unit = "bit"

    def __init__(
        self, field: Field, width: int, where: str, register_access: Access | None = None
    ) -> None:
        super().__init__(FieldNaming.label(field), where)
        self.field = field
        self.width = width
        self.register_access = register_access

    def ranges(self) -> list[tuple[int, int]]:
        """The bits the field occupies in the register, each run cut off at the width."""
        return [
            (first, min(last, self.width - 1))
            for first, last in self.field.runs()
            if first < self.width
        ]

    def bits(self) -> list[BitValidation]:
        """The field's bits, one per position, each with the field as its claimant."""
        positions = {p for first, last in self.ranges() for p in range(first, last + 1)}
        return [BitValidation(position, self.owner, self.where) for position in sorted(positions)]

    def sets(self) -> list[EnumSetValidation]:
        """The field's enumerated sets, each judged against the field's own width."""
        where = f"{self.where}.{self.owner}"
        return [
            EnumSetValidation(enum_set, self.field.bit_width, where, self.field.access)
            for enum_set in self.field.enum_sets
        ]

    def enum_findings(self) -> list[Finding]:
        """What is wrong with the field's enumerated sets: each one alone, then each pair."""
        sets = self.sets()
        findings = [finding for enum_set in sets for finding in enum_set.findings()]
        for index, first in enumerate(sets):
            for second in sets[index + 1 :]:
                findings += first.compare(second)
        return findings

    def effects(self) -> list[Rule]:
        """Check the field's write behaviour, read action and write constraint."""
        where = f"{self.where}.{self.owner}"
        return access_rules(
            self.field,
            self.field.bit_width,
            where,
            write_set=self.field.enum_set_for(EnumUsage.WRITE),
        )

    def effect_findings(self) -> list[Finding]:
        """Report incompatible effects and write constraints."""
        return [finding for effect in self.effects() for finding in effect.findings()]

    def access_findings(self) -> list[Finding]:
        """The field's access, where it goes beyond the access of its register."""
        where = f"{self.where}.{self.owner}"
        return AccessValidation(self.field.access, self.register_access, where).findings()

    def content_findings(self) -> list[Finding]:
        """What is wrong inside the field, whatever its width."""
        return self.access_findings() + self.enum_findings() + self.effect_findings()

    def _past_width(self) -> list[Finding]:
        """Bits past the register's width, for a field that is not a copy of a template."""
        if self.field.expanded_from is not None or self.field.fits_in(self.width):
            return []
        last = self.field.end_bit - 1
        return [
            Finding(
                Severity.ERROR,
                f"{self.where}.{self.owner}: bits {self.field.bit_offset}..{last} run past the "
                f"{self.width}-bit register",
            )
        ]

    def findings(self) -> list[Finding]:
        """What is wrong with the field alone: its width, then its content."""
        return self._past_width() + self.content_findings()

    @staticmethod
    def check_all(fields: Sequence[FieldValidation]) -> list[Finding]:
        """What is wrong with each of a register's fields."""
        findings: list[Finding] = []
        past: dict[tuple[str, int], list[FieldValidation]] = {}
        total: dict[tuple[str, int], int] = {}
        for resolution in fields:
            template = resolution.field.expanded_from
            if template is None:
                findings += resolution.findings()
                continue
            findings += resolution.content_findings()
            origin = resolution.field.origin
            key = origin.key if origin is not None else (template, 0)
            total[key] = total.get(key, 0) + 1
            if not resolution.field.fits_in(resolution.width):
                past.setdefault(key, []).append(resolution)
        for key, copies in past.items():
            template = key[0]
            names = f"{copies[0].field.name}..{copies[-1].field.name}"
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{copies[0].where}.{template}: {names} ({len(copies)} of its "
                    f"{total[key]} copies) run past the {copies[0].width}-bit register",
                )
            )
        return findings

    def is_placeholder(self) -> bool:
        """Whether the field's name only marks unused bits, as ``Reserved`` does."""
        return Identifier.is_placeholder(self.field.name)

    def _extent(self) -> str:
        """Where the field sits, as a message says it: ``bit 5`` or ``bits 0..3``."""
        first = self.field.bit_offset
        last = max((end for _, end in self.field.runs()), default=self.field.msb)
        return f"bit {first}" if first == last else f"bits {first}..{last}"

    def same_name(self, other: FieldValidation) -> list[Finding]:
        """The name this field shares with ``other``, which would make one constant twice."""
        if self.field.name != other.field.name or self.is_placeholder():
            return []
        return [
            Finding(
                Severity.WARNING,
                f"{self.where}: the name {self.field.name} is used by two fields "
                f"({self._extent()} and {other._extent()})",
            )
        ]

    def _shared_bits(self, other: FieldValidation) -> list[Finding]:
        """The bits this field shares with ``other``, judged by the bit class."""
        if not any(a <= d and c <= b for a, b in self.ranges() for c, d in other.ranges()):
            return []
        return BitValidation.compare_all(self.bits(), other.bits())

    def compare(self, other: CollisionValidation) -> list[Finding]:
        """Cross-verify this field with another: the name they share, then the bits."""
        if not isinstance(other, FieldValidation):
            raise TypeError("a field is compared with another field")
        template = self.field.expanded_from
        if template is not None and template == other.field.expanded_from:
            left, right = self.field.origin, other.field.origin
            if left is None or right is None or left.key == right.key:
                return []
        return self.same_name(other) + self._shared_bits(other)
