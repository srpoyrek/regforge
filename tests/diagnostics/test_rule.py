"""Rule: diagnostics returned by a hardware rule."""

import pytest

from regforge.diagnostics import Finding, Rule, Severity


class _Both(Rule):
    def findings(self) -> list[Finding]:
        return [Finding(Severity.WARNING, "P.R: first"), Finding(Severity.ERROR, "P.R: second")]


class _Neither(Rule):
    def findings(self) -> list[Finding]:
        return []


def test_the_base_cannot_be_built_without_saying_what_it_finds():
    with pytest.raises(TypeError):
        Rule()


def test_the_report_is_one_finding_per_line():
    assert str(_Both()) == "warning: P.R: first\nerror: P.R: second"


def test_an_element_with_nothing_wrong_has_an_empty_report():
    assert str(_Neither()) == ""
