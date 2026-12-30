"""Access diagnostics apply at either level of a register."""

import pytest

from regforge.ir import Access, Field, ReadAction, Register, WriteConstraint
from regforge.validation.device.peripheral.register.access_behavior import access_rules


@pytest.mark.parametrize("element", [Register("R", 0, size=2), Field("F", 0, 2)])
def test_read_action_and_range_use_the_supplied_path_and_width(element):
    element.access = Access.WRITE_ONLY
    element.read_action = ReadAction.CLEAR
    element.write_constraint = WriteConstraint(minimum=0, maximum=4)
    rules = access_rules(element, 2, "DMA.CH.CTRL")
    messages = [str(finding) for rule in rules for finding in rule.findings()]
    assert len(messages) == 2
    assert "DMA.CH.CTRL: readAction clear" in messages[0]
    assert "DMA.CH.CTRL: writeConstraint range 0..4" in messages[1]
