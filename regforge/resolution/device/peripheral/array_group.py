"""Validate each expanded array in the scope of its immediate parent."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Generic, TypeVar

from regforge.finding import Finding, Severity
from regforge.ir import ArrayGroup, Cluster, Field, Peripheral, Register, array_groups
from regforge.resolution.base import Resolution
from regforge.resolution.device.peripheral.dim import DimResolution
from regforge.resolution.device.peripheral.dim_origin import DimOriginResolution

T = TypeVar("T", Peripheral, Cluster, Register, Field)


def _position(member: Peripheral | Cluster | Register | Field) -> int:
    if isinstance(member, Field):
        return member.bit_offset
    if isinstance(member, Peripheral):
        return member.base_address
    return member.address_offset


class ArrayGroupResolution(Resolution, Generic[T]):
    """Check membership and spacing against the source declaration without changing the tree."""

    def __init__(self, group: ArrayGroup[T], where: str) -> None:
        self.group = group
        self.where = where

    def findings(self) -> list[Finding]:
        """Check individual origins before comparing their positions within the group."""
        group, dim = self.group, self.group.dim
        path = f"{self.where}.{group.template}"
        findings: list[Finding] = []
        if group.count != dim.count:
            findings.append(
                Finding(Severity.WARNING, f"{path}: found {group.count} of {dim.count} copies")
            )
        labels = None
        if dim.index is not None and dim.count is not None:
            labels = DimResolution.effective_labels(dim, path, [])
        seen: set[int] = set()
        base = None
        declaration = None
        for member in group.copies:
            origin = member.origin
            name = f"{self.where}.{member.name}"
            if origin is None or origin.template != group.template or origin.dim != dim:
                findings.append(Finding(Severity.ERROR, f"{name}: inconsistent origin for {path}"))
                continue
            if declaration is None:
                declaration = origin.declaration
            elif origin.declaration != declaration:
                findings.append(Finding(Severity.ERROR, f"{name}: another declaration of {path}"))
                continue
            problems = DimOriginResolution(origin, name, labels).findings()
            if problems:
                findings.extend(problems)
                continue
            if origin.index in seen:
                findings.append(
                    Finding(Severity.ERROR, f"{name}: repeated copy index {origin.index} in {path}")
                )
            seen.add(origin.index)
            position = _position(member)
            if base is None:
                base = position - origin.offset
            if position != base + origin.offset:
                findings.append(
                    Finding(
                        Severity.ERROR,
                        f"{name}: position {position:#x} does not match {path} copy "
                        f"{origin.index} at {base + origin.offset:#x}",
                    )
                )
        return findings


def check_groups(members: Sequence[T], where: str) -> list[Finding]:
    """Check declarations independently in one list of siblings."""
    return [
        finding
        for group in array_groups(members)
        for finding in ArrayGroupResolution(group, where).findings()
    ]
