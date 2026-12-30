"""The compact array rows for one list of sibling elements."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

from markupsafe import Markup

from regforge.ir import ArrayGroup, Cluster, Field, Peripheral, Register, compact
from regforge.writers.html.context import ElementHtml
from regforge.writers.html.wording import anchor

T = TypeVar("T", Peripheral, Cluster, Register, Field)


class ArrayGroupHtml(ElementHtml):
    """Describe expanded groups and kept arrays beside their detailed entries."""

    def rows(self, elements: Sequence[T], parent: str = "", prefix: str = "") -> list[Markup]:
        """Render each template once, with register links relative to its enclosing cluster."""
        if not any(e.origin is not None or e.dim is not None for e in elements):
            return []
        rows = []
        for item in compact(elements):
            if isinstance(item, ArrayGroup):
                first = item.copies[0]
                dim = item.dim
                template = prefix + item.template
                names = item.names
            else:
                if item.dim is None or not item.dim.array:
                    continue
                first = item
                dim = item.dim
                template = prefix + item.name
                names = (item.name,)
            members = []
            for name in names:
                target = None
                if isinstance(first, Peripheral):
                    target = anchor(name)
                elif isinstance(first, Register):
                    target = anchor(parent, prefix + name)
                members.append((target, prefix + name))
            rows.append(
                self._fill(
                    "array_group.html.j2",
                    pattern=template,
                    group=first.alternate_group if isinstance(first, Register) else None,
                    kind=type(first).__name__,
                    dim=dim,
                    step=(
                        f"{dim.stride} bits"
                        if isinstance(first, Field)
                        else f"{dim.stride:#x} units"
                    ),
                    members=members,
                )
            )
        return rows
