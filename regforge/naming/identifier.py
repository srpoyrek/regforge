"""Names are paths of hardware components until a writer chooses a spelling."""

from __future__ import annotations

import re
from dataclasses import dataclass

_RESERVED = re.compile(r"reserved[_0-9]*", re.IGNORECASE)


@dataclass(frozen=True)
class Identifier:
    """Keep a path intact so CH.CTRL and CH_CTRL stay distinct."""

    parts: tuple[str, ...] = ()

    def child(self, name: str) -> Identifier:
        return Identifier((*self.parts, name))

    def __str__(self) -> str:
        return ".".join(self.parts)

    @staticmethod
    def is_placeholder(name: str) -> bool:
        """Only Reserved followed by underscores or digits can repeat as an unused label."""
        return _RESERVED.fullmatch(name) is not None
