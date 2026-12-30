"""HTML link targets and display labels for a single document."""

from __future__ import annotations

from regforge.ir import Peripheral, Register
from regforge.naming import Identifier, NameScope


class HtmlNaming:
    """Keep the hardware path readable and disambiguate only the link."""

    def __init__(self) -> None:
        self._ids = NameScope()
        self.targets: dict[int, str] = {}

    @staticmethod
    def anchor(*parts: str) -> str:
        return str(Identifier(parts)).replace(" ", "_")

    def assign(self, element: Peripheral | Register, *parts: str) -> None:
        """Allocate an ID per declaration even if two labels are identical."""
        self.targets[id(element)] = self._ids.allocate(self.anchor(*parts), separator=":")

    @staticmethod
    def register_label(path: str, register: Register) -> tuple[str, str | None]:
        """Show the vendor display name beside the resolved path."""
        return path, register.display_name

    @staticmethod
    def sibling(path: str, name: str) -> str:
        """Link an alternate view inside the same cluster."""
        parent, separator, _ = path.rpartition(".")
        return parent + separator + name
