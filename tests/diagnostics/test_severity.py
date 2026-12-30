"""Stable severity names in output."""

from regforge.diagnostics import Severity


def test_severity_values_are_the_words_the_log_prints():
    assert [severity.value for severity in Severity] == ["warning", "error"]
