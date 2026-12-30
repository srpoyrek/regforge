"""Decide how each repeated declaration expands."""

from __future__ import annotations

from regforge.diagnostics import Finding, Rule, Severity
from regforge.ir import (
    Cluster,
    Dim,
    Field,
    Peripheral,
    Register,
)
from regforge.naming import (
    DimNaming,
    RegisterNaming,
)


class DimResolution(Rule):
    """Decide how a declaration expands and report problems without changing its input."""

    def __init__(self, dim: Dim, name: str, where: str, *, peripheral: bool = False) -> None:
        self.dim = dim
        self.where = where
        self.pattern = name
        self.keep_array = (
            DimNaming.is_array(name)
            and not peripheral
            and dim.increment is not None
            and dim.length > 0
        )
        self._findings: list[Finding] = []
        self.labels = self._plan()

    def findings(self) -> list[Finding]:
        """Return all decisions that need the author's attention."""
        return list(self._findings)

    def _report(self, severity: Severity, message: str) -> None:
        self._findings.append(Finding(severity, f"{self.where}: {message}"))

    def _plan(self) -> list[str] | None:
        """Return copy labels, an empty list to drop, or None for one retained element."""
        dim = self.dim
        if dim.length == 0:
            self._report(Severity.WARNING, "<dim> 0 declares nothing -- dropped")
            return []
        if dim.increment is None:
            bare = DimNaming.bare(self.pattern)
            self._report(
                Severity.ERROR,
                f"<dim> {dim.length} without <dimIncrement> -- the copies' addresses "
                f"are unknown; emitted as one instance, {bare}",
            )
            return None
        if not self.keep_array and dim.stride == 0 and dim.length > 1:
            self._report(
                Severity.ERROR, f"<dimIncrement> 0 puts all {dim.length} copies at one address"
            )
        self._check_indices()
        if self.keep_array:
            if dim.index is not None:
                self._report(
                    Severity.WARNING,
                    f"dimIndex ignored -- array elements are indexed 0..{dim.length - 1} "
                    "by the language, not by labels",
                )
            return None
        if DimNaming.is_array(self.pattern):
            self._report(
                Severity.WARNING,
                f"a peripheral is an instance, not an array -- emitted as {dim.length} "
                "separately named instances",
            )
        labels = self.effective_labels(dim, self.where, self._findings)
        pattern = DimNaming.copy_pattern(self.pattern)
        self._check_pattern(pattern, labels)
        self.pattern = pattern
        return labels

    def _check_indices(self) -> None:
        """A named array index must identify one member of this declaration."""
        names: set[str] = set()
        values: set[int] = set()
        for entry in self.dim.array_index:
            name = entry.name
            value = entry.value
            if not name:
                self._report(Severity.WARNING, "dimArrayIndex entry has no name")
            elif name in names:
                self._report(Severity.WARNING, f"dimArrayIndex name '{name}' is repeated")
            names.add(name)
            if value is None or entry.is_default or entry.is_pattern:
                self._report(Severity.ERROR, f"dimArrayIndex '{name}' needs one explicit index")
            elif not 0 <= value < self.dim.length:
                self._report(
                    Severity.ERROR,
                    f"dimArrayIndex '{name}' = {value} is outside 0..{self.dim.length - 1}",
                )
            elif value in values:
                self._report(Severity.WARNING, f"dimArrayIndex {value} has multiple names")
            else:
                values.add(value)

    @staticmethod
    def effective_labels(dim: Dim, where: str, findings: list[Finding]) -> list[str]:
        """Fit the source labels to the count, clean them and disambiguate duplicates."""
        labels = DimNaming.normalized_labels(dim)
        if dim.index is None:
            return labels
        if len(dim.index) != dim.length:
            fix = (
                "missing labels take their index"
                if len(dim.index) < dim.length
                else "extra labels dropped"
            )
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{where}: dimIndex gives {len(dim.index)} label(s) for <dim> {dim.length} "
                    f"-- trusting <dim>: {fix}",
                )
            )
        for label, cleaned in zip(dim.index, labels):
            if label != cleaned:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{where}: dimIndex label '{label}' is not an identifier "
                        f"-- using '{cleaned}'",
                    )
                )
        distinct = DimNaming.distinct_labels(labels)
        if distinct != labels:
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{where}: dimIndex labels repeat ({','.join(labels)}) -- two copies cannot "
                    f"share a name; falling back to 0..{dim.length - 1}",
                )
            )
        return distinct

    def _check_pattern(self, pattern: str, labels: list[str]) -> None:
        """Explain how a missing or repeated placeholder affects the copy names."""
        count = self.pattern.count(DimNaming.COPY)
        if not count:
            first = DimNaming.expand(pattern, labels[0])
            last = DimNaming.expand(pattern, labels[-1])
            self._report(
                Severity.WARNING,
                "<dim> on a name without a %s placeholder -- copies are named "
                f"{first}..{last} (index appended); put %s in the name to choose where it goes",
            )
        elif count > 1:
            example = DimNaming.expand(pattern, labels[0])
            self._report(
                Severity.WARNING,
                f"name has {count} %s placeholders (the spec allows one) "
                f"-- every occurrence takes the same label ({example})",
            )


def _keep_as_array(element: Register | Cluster | Field) -> None:
    """Retain the array shape after validation, with a bare name for the writers."""
    assert element.dim is not None
    element.name = DimNaming.array_name(element.name)
    element.dim.array = True
    element.dim.index = None
    if isinstance(element, Register) and element.display_name:
        element.display_name = RegisterNaming.display(element.display_name)
    if isinstance(element, Cluster) and not element.header_struct_name:
        element.header_struct_name = element.dim.name


def _keep_one(element: Register | Cluster | Field | Peripheral, template: str) -> None:
    """Leave a template that cannot be expanded as a single, placeholder-free instance."""
    element.name = DimNaming.bare(element.name)
    if isinstance(element, Register) and element.display_name:
        element.display_name = RegisterNaming.display(element.display_name)
    element.dim = None
    element.expanded_from = template
