"""Reserve alternate view names in one register and cluster scope."""

from __future__ import annotations

import os.path
import re
from collections.abc import Iterable
from typing import TYPE_CHECKING

from regforge.naming.collision import NameScope
from regforge.naming.device.peripheral.register.register import RegisterNaming

if TYPE_CHECKING:
    from regforge.ir import Register


_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


class AlternateSetNaming:
    """Number generated views before affixing, checking the final names for collisions."""

    def __init__(
        self,
        registers: Iterable[str],
        clusters: Iterable[str],
        before: str = "",
        after: str = "",
    ) -> None:
        self.before = before
        self.after = after
        self._scope = NameScope(clusters, key=str.upper)
        for name in registers:
            self._scope.claim(self._affixed(name))

    def _affixed(self, name: str) -> str:
        return RegisterNaming.affix(name, self.before, self.after)

    def view(self, name: str, group: str) -> str:
        return self._scope.allocate(f"{name}_{group}", spell=self._affixed)

    @staticmethod
    def union_naming(
        views: list[Register], siblings: set[str]
    ) -> tuple[str, tuple[str, ...], str | None]:
        """The union member's name, its views' names inside it, and why a fallback was taken."""
        names = [view.name for view in views]
        prefix = os.path.commonprefix(names).rstrip("_")
        remainders = tuple(name[len(prefix) :].lstrip("_") for name in names)
        usable = bool(prefix) and _IDENTIFIER.fullmatch(prefix) is not None
        distinct = all(_IDENTIFIER.fullmatch(part) for part in remainders) and len(
            set(remainders)
        ) == len(remainders)
        if usable and distinct and prefix not in siblings:
            return prefix, remainders, None
        reason = None
        if usable and distinct:
            reason = f"the common prefix '{prefix}' is already a member of the block"
        return names[0], tuple(names), reason


union_naming = AlternateSetNaming.union_naming
