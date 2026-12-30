"""Select alternate register targets and connect views at a common offset."""

from __future__ import annotations

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import (
    AlternateSet,
    Cluster,
    Device,
    Peripheral,
    Register,
)
from regforge.naming import (
    AlternateSetNaming,
    DimNaming,
)
from regforge.traversal import walk_blocks


class AlternateSetResolution(Rule):
    """One register's ``<alternateRegister>``, and whether the rules let it join that word."""

    def __init__(
        self, register: Register, wanted: str, candidates: list[Register], where: str
    ) -> None:
        self.register = register
        self.wanted = wanted
        self.candidates = candidates
        self.where = where
        self._judged: tuple[Register | None, list[Finding]] | None = None

    @staticmethod
    def same_shape(register: Register, other: Register) -> bool:
        """Whether both are single registers, or arrays of the same count and stride."""
        if register.dim is None or other.dim is None:
            return register.dim is None and other.dim is None
        return (register.dim.count, register.dim.increment) == (
            other.dim.count,
            other.dim.increment,
        )

    def target(self) -> Register | None:
        """The register the declaration names, or ``None`` when the rules refuse it."""
        return self._judge()[0]

    def findings(self) -> list[Finding]:
        """Everything the rules find wrong with the declaration."""
        return list(self._judge()[1])

    @property
    def label(self) -> str:
        """The dotted path that starts every message."""
        return f"{self.where}.{self.register.name}"

    def _judge(self) -> tuple[Register | None, list[Finding]]:
        if self._judged is None:
            self._judged = self._decide()
        return self._judged

    def _matched(self, findings: list[Finding]) -> tuple[Register | None, bool]:
        """The candidate the name points at, and whether the rules already refused it."""
        matches = [
            candidate
            for candidate in self.candidates
            if DimNaming.matches(candidate.name, self.wanted, expanded_from=candidate.expanded_from)
        ]
        if DimNaming.is_copy_template(self.wanted):
            return self._matched_copy(matches, findings)
        return next(iter(matches), None), False

    def _matched_copy(
        self, copies: list[Register], findings: list[Finding]
    ) -> tuple[Register | None, bool]:
        """Choose the corresponding copy by index."""
        if not copies:
            return None, False
        if self.register.expanded_from is None:
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{self.label}: alternateRegister names the template '{self.wanted}' -- "
                    f"resolved to its first copy, {copies[0].name}",
                )
            )
            return copies[0], False
        origin = self.register.origin
        if origin is not None and origin.count == len(copies):
            return copies[origin.index], False
        siblings = [c for c in self.candidates if c.expanded_from == self.register.expanded_from]
        if len(siblings) != len(copies):
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{self.label}: alternateRegister '{self.wanted}' expands to {len(copies)} "
                    f"copies, not {len(siblings)} -- left unrelated",
                )
            )
            return None, True
        return copies[siblings.index(self.register)], False

    def _decide(self) -> tuple[Register | None, list[Finding]]:
        """The target the rules allow, with everything they found wrong on the way."""
        findings: list[Finding] = []
        target, refused = self._matched(findings)
        if refused:
            return None, findings
        if target is None:
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{self.label}: alternateRegister '{self.wanted}' -- no register of that "
                    f"name in {self.where}; treated as an ordinary register",
                )
            )
            return None, findings
        if target is self.register:
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{self.label}: alternateRegister names itself -- ignored",
                )
            )
            return None, findings
        if not self.same_shape(self.register, target):
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{self.label}: alternateRegister '{target.name}' has a different <dim> "
                    "shape -- left unrelated",
                )
            )
            return None, findings
        if target.address_offset != self.register.address_offset:
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{self.label}: alternateRegister '{target.name}' is at offset "
                    f"0x{target.address_offset:X}, not 0x{self.register.address_offset:X} -- an "
                    "alternate view must share the offset; left unrelated",
                )
            )
            return None, findings
        return target, findings


def _name_groups(
    registers: list[Register], names: AlternateSetNaming, declared: set[int]
) -> dict[int, Register]:
    """Choose primary views and link only grouped duplicates sharing a location and shape."""
    by_name: dict[str, list[Register]] = {}
    for register in registers:
        by_name.setdefault(register.name, []).append(register)
    implied: dict[int, Register] = {}
    for sharing in by_name.values():
        if len(sharing) < 2:
            continue
        primary = next((r for r in sharing if not r.alternate_group), sharing[0])
        for register in sharing:
            if not register.alternate_group:
                continue
            register.name = names.view(register.name, register.alternate_group)
            if (
                register is not primary
                and id(register) not in declared
                and register.address_offset == primary.address_offset
                and AlternateSetResolution.same_shape(register, primary)
            ):
                implied[id(register)] = primary
    return implied


def _link_alternates(
    where: str, block: Peripheral | Cluster, affixes: tuple[str, str], findings: list[Finding]
) -> list[AlternateSet]:
    """Merge the declared and implied views of one block into sets, primary first."""
    sets = block.alternate_sets
    registers = [view for alternate_set in sets for view in alternate_set.views]
    names = AlternateSetNaming(
        (register.name for register in registers),
        (cluster.name for cluster in block.clusters),
        *affixes,
    )
    declared = {id(view) for group in sets if group.joins for view in group.views}
    implied = _name_groups(registers, names, declared)
    parent: dict[int, int] = {id(register): id(register) for register in registers}

    def find(key: int) -> int:
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for alternate_set in sets:
        for view in alternate_set.views[1:]:
            parent[find(id(view))] = find(id(alternate_set.primary))
    linked: set[int] = set()  # registers whose own declaration was accepted
    for alternate_set in sets:
        for register in alternate_set.views:
            if alternate_set.joins is not None:
                rules = AlternateSetResolution(register, alternate_set.joins, registers, where)
                findings.extend(rules.findings())
                target = rules.target()
            else:
                target = implied.get(id(register))
            if target is None:
                continue
            linked.add(id(register))
            parent[find(id(register))] = find(id(target))
    groups: dict[int, list[Register]] = {}
    for register in registers:
        groups.setdefault(find(id(register)), []).append(register)
    merged: list[AlternateSet] = []
    for members in groups.values():
        # The primary is the view nothing points away from; a cycle (A alt B,
        # B alt A) has none, and file order decides.
        primary = next((member for member in members if id(member) not in linked), members[0])
        merged.append(AlternateSet((primary, *(m for m in members if m is not primary))))
    return merged


def resolve_alternates(device: Device) -> list[Finding]:
    """Merge every ``alternateRegister`` into one set of views, block by block."""
    findings: list[Finding] = []
    for peripheral in device.peripherals:
        affixes = (peripheral.prepend_to_name or "", peripheral.append_to_name or "")
        for block in walk_blocks(peripheral):
            block.owner.alternate_sets = _link_alternates(
                block.path, block.owner, affixes, findings
            )
    return findings
