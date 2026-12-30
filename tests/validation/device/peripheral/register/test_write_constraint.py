"""Write constraint checks for one register or field."""

import pytest

from regforge.diagnostics import Severity
from regforge.ir import Access, EnumeratedValue, EnumSet, WriteConstraint
from regforge.validation import WriteConstraintValidation


def _rule(constraint, access=Access.READ_WRITE, **kwargs):
    return WriteConstraintValidation(constraint, access, 3, "P.R.F", **kwargs)


@pytest.mark.parametrize(
    "constraint",
    [
        WriteConstraint(minimum=0, maximum=7),
        WriteConstraint(minimum=0, maximum=0),
        WriteConstraint(minimum=7, maximum=7),
        WriteConstraint(write_as_read=True),
    ],
)
def test_valid_constraints_are_silent(constraint):
    assert str(_rule(constraint)) == ""


@pytest.mark.parametrize(
    ("constraint", "reason"),
    [
        (WriteConstraint(), "exactly one"),
        (WriteConstraint(minimum=1), "both minimum and maximum"),
        (WriteConstraint(maximum=1), "both minimum and maximum"),
        (WriteConstraint(minimum=4, maximum=2), "minimum 4 exceeds maximum 2"),
        (WriteConstraint(minimum=-1, maximum=0), "does not fit in 3 bits"),
        (WriteConstraint(minimum=0, maximum=8), "does not fit in 3 bits"),
        (WriteConstraint(write_as_read=True, use_enumerated_values=True), "exactly one"),
        (WriteConstraint(write_as_read=True, minimum=0, maximum=7), "exactly one"),
    ],
)
def test_invalid_declarations_are_errors(constraint, reason):
    (finding,) = _rule(constraint).findings()
    assert finding.severity is Severity.ERROR
    assert finding.message.startswith("P.R.F: writeConstraint ")
    assert reason in finding.message


@pytest.mark.parametrize(
    "constraint",
    [WriteConstraint(write_as_read=False), WriteConstraint(use_enumerated_values=False)],
)
def test_false_flags_do_not_restrict_writes(constraint):
    assert _rule(constraint, Access.READ_ONLY).findings() == []


@pytest.mark.parametrize(
    "constraint",
    [
        WriteConstraint(write_as_read=True),
        WriteConstraint(use_enumerated_values=True),
        WriteConstraint(minimum=0, maximum=1),
    ],
)
def test_read_only_access_gets_one_warning(constraint):
    assert str(_rule(constraint, Access.READ_ONLY)) == (
        "warning: P.R.F: writeConstraint restricts writes, but access is read-only"
    )


@pytest.mark.parametrize("access", [Access.WRITE_ONLY, Access.WRITE_ONCE])
def test_write_as_read_needs_read_access(access):
    (finding,) = _rule(WriteConstraint(write_as_read=True), access).findings()
    assert finding.severity is Severity.WARNING
    assert f"writeAsRead requires a read, but access is {access.value}" in finding.message


@pytest.mark.parametrize("access", [None, Access.READ_WRITE_ONCE])
def test_write_as_read_allows_read_write_once_or_unresolved_access(access):
    assert _rule(WriteConstraint(write_as_read=True), access).findings() == []


@pytest.mark.parametrize(
    "values", [None, EnumSet(), EnumSet([EnumeratedValue("OTHER", None, is_default=True)])]
)
def test_an_enum_constraint_needs_an_explicit_write_value(values):
    (finding,) = _rule(WriteConstraint(use_enumerated_values=True), write_set=values).findings()
    assert finding.severity is Severity.WARNING
    assert "useEnumeratedValues requires an explicit value" in finding.message


@pytest.mark.parametrize("mask", [0, 3])
def test_zero_and_patterns_are_explicit_values(mask):
    values = EnumSet([EnumeratedValue("IDLE", 0, dont_care=mask)])
    assert _rule(WriteConstraint(use_enumerated_values=True), write_set=values).findings() == []


def test_a_register_default_leaves_enum_checks_to_its_fields():
    assert _rule(WriteConstraint(use_enumerated_values=True), has_fields=True).findings() == []
