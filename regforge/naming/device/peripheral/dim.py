"""Shared spellings for a repeated declaration and its copies."""

from __future__ import annotations

import re


class DimNaming:
    """Substitute copy labels and recognize an array in a reference."""

    COPY = "%s"
    ARRAY = "[%s]"

    @classmethod
    def array_name(cls, name: str) -> str:
        return name.replace(cls.ARRAY, "")

    @classmethod
    def bare(cls, name: str) -> str:
        return cls.array_name(name).replace(cls.COPY, "")

    @classmethod
    def stem(cls, pattern: str) -> str:
        return cls.bare(pattern).strip("_")

    @classmethod
    def expand(cls, pattern: str, label: str) -> str:
        return pattern.replace(cls.COPY, label)

    @classmethod
    def is_array(cls, name: str) -> bool:
        return cls.ARRAY in name

    @classmethod
    def has_placeholder(cls, name: str) -> bool:
        return cls.COPY in name

    @classmethod
    def is_copy_template(cls, name: str) -> bool:
        return cls.has_placeholder(name) and not cls.is_array(name)

    @classmethod
    def copy_pattern(cls, name: str) -> str:
        """Normalize a declaration that resolution has decided to expand."""
        return name.replace(cls.ARRAY, cls.COPY) if cls.has_placeholder(name) else name + cls.COPY

    @classmethod
    def matches(cls, name: str, segment: str, *, expanded_from: str | None = None) -> bool:
        """A template reference names its own copies, even when another name looks similar."""
        if cls.has_placeholder(segment) and expanded_from == segment:
            return True
        if cls.is_copy_template(segment):
            return False
        return name == cls.array_name(segment)

    @staticmethod
    def clean_label(label: str, position: int) -> str:
        return re.sub(r"[^A-Za-z0-9_]", "_", label).strip("_") or str(position)

    @staticmethod
    def valid_label(label: str) -> bool:
        return re.fullmatch(r"[A-Za-z0-9_]+", label) is not None
