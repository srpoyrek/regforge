"""Reserve alternate view names in one register and cluster scope."""

from __future__ import annotations

from collections.abc import Iterable

from regforge.naming.collision import NameScope
from regforge.naming.device.peripheral.register.register import RegisterNaming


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
