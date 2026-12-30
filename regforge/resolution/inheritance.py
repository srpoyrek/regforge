"""Helpers for inheritance and default selection."""

from __future__ import annotations

from typing import TypeVar

_T = TypeVar("_T")


_PATH_SEPARATOR = "."


def _first(*values: _T | None) -> _T | None:
    """Return the first value that is not ``None`` (``None`` if all are)."""
    for value in values:
        if value is not None:
            return value
    return None
