"""Build access checks from resolved register and field settings."""

from __future__ import annotations

from regforge.diagnostics import Rule
from regforge.ir import AccessBehavior, EnumSet

from .modified_write_values import ModifiedWriteValuesValidation
from .read_action import ReadActionValidation
from .write_constraint import WriteConstraintValidation


def access_rules(
    element: AccessBehavior,
    width: int,
    where: str,
    *,
    write_set: EnumSet | None = None,
    has_fields: bool = False,
) -> list[Rule]:
    """Apply the same checks to a field or a register supplying field defaults."""
    rules: list[Rule] = []
    access = element.effective_access
    if element.modified_write_values is not None:
        rules.append(ModifiedWriteValuesValidation(element.modified_write_values, access, where))
    if element.read_action is not None:
        rules.append(ReadActionValidation(element.read_action, access, where))
    if element.write_constraint is not None:
        rules.append(
            WriteConstraintValidation(
                element.write_constraint,
                access,
                width,
                where,
                write_set=write_set,
                has_fields=has_fields,
            )
        )
    return rules
