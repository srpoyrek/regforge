"""Finding: one thing a rule found wrong, and how seriously to take it."""

import regforge
from regforge.diagnostics import Finding, Severity


def test_str_is_the_severity_then_the_message():
    assert (
        str(Finding(Severity.WARNING, "P.R: bit 1 is claimed")) == "warning: P.R: bit 1 is claimed"
    )
    assert str(Finding(Severity.ERROR, "P.R: past the end")) == "error: P.R: past the end"


def test_public_api_exports_the_diagnostic_classes():
    assert regforge.Finding is Finding
    assert regforge.Severity is Severity
