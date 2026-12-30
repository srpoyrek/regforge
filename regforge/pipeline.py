"""Shared conversion order for CLI and Python callers."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Literal

from .diagnostics import Finding, Severity
from .ir import Device
from .provenance import Provenance
from .readers.base import Reader, Source
from .resolution import (
    apply_name_affixes,
    expand_dim,
    resolve_alternates,
    resolve_defaults,
    resolve_derived,
)
from .validation import run_checks
from .writers.base import Writer

Stage = Literal["read", "dim", "derived", "alternates", "defaults", "checks"]
Reporter = Callable[[Stage, Device, Sequence[Finding]], None]


@dataclass(frozen=True)
class Conversion:
    """Rendered text, resolved hardware and diagnostics in processing order."""

    output: str
    device: Device
    findings: tuple[Finding, ...]


def _warnings(messages: Sequence[str]) -> list[Finding]:
    return [Finding(Severity.WARNING, message) for message in messages]


def prepare_device(device: Device, *, report: Reporter | None = None) -> list[Finding]:
    """Resolve a freshly read device in place and return diagnostics before rendering."""
    findings: list[Finding] = []

    def record(stage: Stage, items: list[Finding]) -> None:
        findings.extend(items)
        if report is not None:
            report(stage, device, items)

    record("dim", expand_dim(device))
    record("derived", _warnings(resolve_derived(device)))
    record("alternates", resolve_alternates(device))
    apply_name_affixes(device)
    record("defaults", _warnings(resolve_defaults(device)))
    record("checks", run_checks(device))
    return findings


def convert(
    source: Source,
    reader: Reader,
    writer: Writer,
    *,
    provenance: Callable[[], Provenance] | None = None,
    report: Reporter | None = None,
) -> Conversion:
    """Read, resolve, validate and render, reporting findings before any writer refusal."""
    device = reader.read(source)
    findings = _warnings(reader.warnings)
    if report is not None:
        report("read", device, findings)
    findings.extend(prepare_device(device, report=report))
    output = writer.render(device, provenance() if provenance is not None else None)
    return Conversion(output, device, tuple(findings))
