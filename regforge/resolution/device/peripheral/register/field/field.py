"""Expand field declarations in bit units."""

from __future__ import annotations

import copy

from regforge.diagnostics import Finding, Severity
from regforge.ir import (
    DimOrigin,
    Field,
    Register,
)
from regforge.naming import (
    DimNaming,
    Identifier,
)
from regforge.resolution.device.peripheral.dim import DimResolution, _keep_as_array, _keep_one
from regforge.validation.device.peripheral.register.field.field import FieldValidation


def _expand_fields(register: Register, where: str, findings: list[Finding]) -> None:
    """Expand the ``%s`` fields of ``register`` in place; the increment is in bits."""
    expanded: list[Field] = []
    for declaration, field_ in enumerate(register.fields):
        if field_.dim is None or field_.dim.array:
            expanded.append(field_)
            continue
        path = str(Identifier((where, field_.name)))
        rule = DimResolution(field_.dim, field_.name, path)
        findings += rule.findings()
        plan = rule.labels
        if rule.keep_array:
            _keep_as_array(field_)
            expanded.append(field_)
        elif plan is None:
            _keep_one(field_, field_.name)
            expanded.append(field_)
        elif not plan:
            continue  # <dim> 0: nothing to emit
        else:
            pattern = rule.pattern
            if field_.dim.stride and field_.dim.copies_overlap(field_.bit_width):
                # Widths are known here, unlike register sizes, so the field
                # overlap can be named at once; the copies are still made.
                findings.append(
                    Finding(
                        Severity.ERROR,
                        f"{path}: increment {field_.dim.stride} bit(s) is smaller than the "
                        f"{field_.bit_width}-bit field -- the copies overlap",
                    )
                )
            for index, label in enumerate(plan):
                clone = copy.deepcopy(field_)
                clone.dim = None
                clone.expanded_from = field_.name
                clone.origin = DimOrigin(field_.name, field_.dim, index, label, declaration)
                clone.name = DimNaming.expand(pattern, label)
                clone.bit_offset = field_.bit_offset + clone.origin.offset
                expanded.append(clone)
    register.fields = expanded


FieldResolution = FieldValidation
