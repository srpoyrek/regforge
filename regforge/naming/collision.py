"""Keep declarations and generated names distinct within one scope."""

from __future__ import annotations

from collections.abc import Callable, Iterable


class NameScope:
    """Reserve declarations first and number generated names in the caller's spelling."""

    def __init__(self, names: Iterable[str] = (), *, key: Callable[[str], str] = str) -> None:
        self._key = key
        self._taken = {key(name) for name in names}
        self._next: dict[str, int] = {}

    def claim(self, name: str) -> bool:
        """Return false when another declaration already owns the name."""
        key = self._key(name)
        if key in self._taken:
            return False
        self._taken.add(key)
        return True

    def allocate(
        self, stem: str, *, separator: str = "_", spell: Callable[[str], str] = str
    ) -> str:
        """Return a local name while reserving its final spelling in this scope."""
        if self.claim(spell(stem)):
            return stem
        key = stem + separator
        number = self._next.get(spell(key), 2)
        for index in range(number, number + len(self._taken) + 1):
            candidate = f"{key}{index}"
            if self.claim(spell(candidate)):
                self._next[spell(key)] = index + 1
                return candidate
        raise ValueError(f"{stem}: naming convention does not preserve numeric suffixes")

    @staticmethod
    def duplicates(members: Iterable[tuple[str, int]]) -> Iterable[tuple[str, int, int]]:
        """Compare repeated declarations with the first location in this scope."""
        first: dict[str, int] = {}
        for name, position in members:
            if name in first:
                yield name, first[name], position
            else:
                first[name] = position
