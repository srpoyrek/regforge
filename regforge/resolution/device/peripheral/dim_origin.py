"""Checks on the origin retained by one expanded array member."""

from __future__ import annotations

from regforge.finding import Finding, Severity
from regforge.ir import DimOrigin
from regforge.resolution.base import Resolution
from regforge.resolution.device.peripheral.dim import DimResolution


class DimOriginResolution(Resolution):
    """Check the recorded index and effective label against the original declaration."""

    def __init__(self, origin: DimOrigin, where: str, labels: list[str] | None = None) -> None:
        self.origin = origin
        self.where = where
        self.labels = labels

    def findings(self) -> list[Finding]:
        """Unresolved dimensions and impossible copy numbers cannot describe an expanded element."""
        origin = self.origin
        dim = origin.dim
        reason = None
        if not origin.template:
            reason = "missing template name"
        elif origin.declaration < 0:
            reason = "negative source position"
        elif dim.array:
            reason = "a kept array cannot also be an expanded copy"
        elif dim.count is None or dim.increment is None or dim.increment < 0:
            reason = "incomplete or invalid dimension"
        elif not 0 <= origin.index < dim.count:
            reason = f"copy index {origin.index} is outside the {dim.count} declared members"
        else:
            labels = self.labels
            if labels is None and dim.index is not None:
                labels = DimResolution.effective_labels(dim, self.where, [])
            expected = labels[origin.index] if labels is not None else str(origin.index)
            if origin.label != expected:
                reason = f"copy {origin.index} has label '{origin.label}', expected '{expected}'"
        if reason is None:
            return []
        return [Finding(Severity.ERROR, f"{self.where}: {origin.template} origin has {reason}")]
