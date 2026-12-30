"""Failure to construct a linear memory layout."""

from __future__ import annotations


class LayoutError(Exception):
    """Raised when a register block cannot form a linear layout."""
