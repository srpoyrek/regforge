"""Shared pipeline order, diagnostics and rendering."""

import pytest

from regforge.ir import Device, Field, Peripheral, Register
from regforge.pipeline import convert, prepare_device
from regforge.readers.svd import SvdReader
from regforge.writers.base import EmitError
from regforge.writers.c import CWriter
from regforge.writers.html import HtmlWriter


@pytest.mark.parametrize("writer", [CWriter(), HtmlWriter()])
def test_both_writers_receive_the_same_prepared_device(minimal_svd_path, writer):
    stages = []
    result = convert(
        minimal_svd_path,
        SvdReader(),
        writer,
        report=lambda name, device, items: stages.append(name),
    )
    assert stages == ["read", "dim", "derived", "alternates", "defaults", "checks"]
    assert not result.findings
    assert len(result.device.peripherals) == 16
    assert result.output == writer.render(result.device)


def test_invalid_field_remains_advisory_for_html_and_fatal_for_c():
    r = Register("CTRL", 0, size=8, fields=[Field("EN", 8, 1)])
    device = Device("D", peripherals=[Peripheral("P", 0, registers=[r])])
    assert any("P.CTRL.EN" in finding.message for finding in prepare_device(device))
    assert 'id="P.CTRL"' in HtmlWriter().render(device)
    with pytest.raises(EmitError, match="P.CTRL.EN"):
        CWriter().render(device)


def test_returned_findings_match_reported_diagnostics_in_order(lint_demo_svd_path):
    seen = []
    result = convert(
        lint_demo_svd_path,
        SvdReader(),
        HtmlWriter(),
        report=lambda stage, device, items: seen.extend(items),
    )
    assert result.findings and result.findings == tuple(seen)
