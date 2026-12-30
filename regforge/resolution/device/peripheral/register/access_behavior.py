"""Build access checks from resolved register and field settings."""

from __future__ import annotations

from regforge.ir import AccessBehavior, EnumSet
from regforge.resolution.base import Resolution

from .modified_write_values import ModifiedWriteValuesResolution
from .read_action import ReadActionResolution
from .write_constraint import WriteConstraintResolution


def access_rules(
    element: AccessBehavior,
    width: int,
    where: str,
    *,
    write_set: EnumSet | None = None,
    has_fields: bool = False,
) -> list[Resolution]:
    """Apply the same checks to a field or a register supplying field defaults."""
    rules: list[Resolution] = []
    access = element.effective_access
    if element.modified_write_values is not None:
        rules.append(ModifiedWriteValuesResolution(element.modified_write_values, access, where))
    if element.read_action is not None:
        rules.append(ReadActionResolution(element.read_action, access, where))
    if element.write_constraint is not None:
        rules.append(
            WriteConstraintResolution(
                element.write_constraint,
                access,
                width,
                where,
                write_set=write_set,
                has_fields=has_fields,
            )
        )
    return rules
