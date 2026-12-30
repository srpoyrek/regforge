"""Direct decisions on each declaration, before expansion changes the model."""

import pytest

from regforge.diagnostics import Severity
from regforge.ir import Dim, EnumeratedValue
from regforge.resolution import DimResolution


@pytest.mark.parametrize(
    ("dim", "labels", "severity"),
    [
        (Dim(0, 4), [], Severity.WARNING),
        (Dim(2, None), None, Severity.ERROR),
        (Dim(2, 0), ["0", "1"], Severity.ERROR),
        (Dim(2, 4, ["X"]), ["X", "1"], Severity.WARNING),
        (Dim(2, 4, ["a b", "#"]), ["a_b", "1"], Severity.WARNING),
        (Dim(2, 4, ["A", "A"]), ["0", "1"], Severity.ERROR),
    ],
)
def test_template_decision_and_diagnostic_are_stable(dim, labels, severity):
    rule = DimResolution(dim, "R%s", "P.R%s")
    assert rule.labels == labels and not rule.keep_array
    assert all(f.severity is severity and f.message.startswith("P.R%s:") for f in rule.findings())
    assert rule.findings() and rule.findings() == rule.findings()


def test_retained_arrays_do_not_expand_or_mutate_the_source_labels():
    dim = Dim(2, 4, ["A", "B"])
    rule = DimResolution(dim, "R[%s]", "P.R[%s]")
    assert rule.keep_array and rule.labels is None
    assert "dimIndex ignored" in str(rule)
    assert dim.index == ["A", "B"] and not dim.array


def test_the_peripheral_exception_and_missing_placeholder_both_give_names():
    rule = DimResolution(Dim(2, 4), "P[%s]", "P[%s]", peripheral=True)
    assert rule.pattern == "P%s" and rule.labels == ["0", "1"]
    assert "separately named" in str(rule)
    assert DimResolution(Dim(2, 4), "R", "P.R").pattern == "R%s"


def test_the_array_index_may_name_a_subset_in_any_order():
    dim = Dim(4, 8, array_index=[EnumeratedValue("TX", 3), EnumeratedValue("RX", 0)])
    assert not DimResolution(dim, "CH[%s]", "P.CH[%s]").findings()


def test_invalid_array_indices_are_reported_with_the_template_path():
    dim = Dim(
        2,
        4,
        array_index=[
            EnumeratedValue("A", 0),
            EnumeratedValue("A", 1),
            EnumeratedValue("B", 1),
            EnumeratedValue("C", 2),
            EnumeratedValue("D", -1),
            EnumeratedValue("E", 0, dont_care=1),
            EnumeratedValue("", None, is_default=True),
        ],
    )
    result = DimResolution(dim, "R[%s]", "P.R[%s]").findings()
    assert all(f.message.startswith("P.R[%s]: dimArrayIndex") for f in result)
    assert sum(f.severity is Severity.ERROR for f in result) == 4
    assert sum(f.severity is Severity.WARNING for f in result) == 3
