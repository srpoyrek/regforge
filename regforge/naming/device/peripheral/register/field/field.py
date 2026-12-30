"""Field names used in diagnostics."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from regforge.ir import Field


class FieldNaming:
    """Keep the count visible on an unexpanded array field."""

    @staticmethod
    def label(field: Field) -> str:
        return f"{field.name}[{field.dim.length}]" if field.dim is not None else field.name
