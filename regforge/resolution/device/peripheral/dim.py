"""Rules shared by repeated peripherals, clusters, registers and fields."""

from __future__ import annotations

import re

from regforge.finding import Finding, Severity
from regforge.ir import Dim
from regforge.resolution.base import Resolution

_COPY = "%s"
_ARRAY = "[%s]"
_IDENTIFIER_TAIL = re.compile(r"[A-Za-z0-9_]+")


class DimResolution(Resolution):
    """Decide how a declaration expands and report problems without changing its input."""

    def __init__(self, dim: Dim, name: str, where: str, *, peripheral: bool = False) -> None:
        self.dim = dim
        self.where = where
        self.pattern = name
        self.keep_array = (
            _ARRAY in name and not peripheral and dim.increment is not None and dim.length > 0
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
            bare = self.pattern.replace(_ARRAY, "").replace(_COPY, "")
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
        if _ARRAY in self.pattern:
            self._report(
                Severity.WARNING,
                f"a peripheral is an instance, not an array -- emitted as {dim.length} "
                "separately named instances",
            )
            self.pattern = self.pattern.replace(_ARRAY, _COPY)
        labels = self.effective_labels(dim, self.where, self._findings)
        self.pattern = self._pattern(labels)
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
        if dim.index is None:
            return [str(i) for i in range(dim.length)]
        labels = list(dim.index)
        if len(labels) != dim.length:
            fix = (
                "missing labels take their index"
                if len(labels) < dim.length
                else "extra labels dropped"
            )
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{where}: dimIndex gives {len(labels)} label(s) for <dim> {dim.length} "
                    f"-- trusting <dim>: {fix}",
                )
            )
            labels = labels[: dim.length] + [str(i) for i in range(len(labels), dim.length)]
        for position, label in enumerate(labels):
            if not _IDENTIFIER_TAIL.fullmatch(label):
                cleaned = re.sub(r"[^A-Za-z0-9_]", "_", label).strip("_") or str(position)
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{where}: dimIndex label '{label}' is not an identifier "
                        f"-- using '{cleaned}'",
                    )
                )
                labels[position] = cleaned
        if len(set(labels)) != len(labels):
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{where}: dimIndex labels repeat ({','.join(labels)}) -- two copies cannot "
                    f"share a name; falling back to 0..{dim.length - 1}",
                )
            )
            labels = [str(i) for i in range(dim.length)]
        return labels

    def _pattern(self, labels: list[str]) -> str:
        """Add a missing placeholder and warn when one name contains several."""
        name, where, findings = self.pattern, self.where, self._findings
        if _COPY not in name:
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{where}: <dim> on a name without a %s placeholder -- copies are named "
                    f"{name}{labels[0]}..{name}{labels[-1]} (index appended) so the header "
                    "compiles; put %s in the name to choose where it goes",
                )
            )
            return name + _COPY
        if name.count(_COPY) > 1:
            findings.append(
                Finding(
                    Severity.WARNING,
                    f"{where}: name has {name.count(_COPY)} %s placeholders (the spec allows one) "
                    f"-- every occurrence takes the same label ({name.replace(_COPY, labels[0])})",
                )
            )
        return name
