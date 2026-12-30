"""Severity of a diagnostic."""

from __future__ import annotations

from enum import Enum


class Severity(Enum):
    """How seriously to treat a :class:`Finding`."""

    WARNING = "warning"
    ERROR = "error"
