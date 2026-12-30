"""Shared behavior of standalone registers and fields."""

import pytest

from regforge.ir import Access, Field, ModifiedWriteValues, ReadAction, Register


@pytest.mark.parametrize("element", [Register("R", 0), Field("F", 0, 1)])
def test_access_uses_current_properties_after_defaults(element):
    assert element.is_safe_to_read and element.is_writable
    assert not element.is_write_once and not element.needs_direct_write
    element.access = Access.WRITE_ONCE
    assert element.is_write_once and element.is_writable and not element.is_readable
    element.access = Access.READ_ONLY
    element.read_action = ReadAction.CLEAR
    assert element.is_readable and not element.is_safe_to_read and not element.is_writable
    element.modified_write_values = ModifiedWriteValues.ONE_TO_CLEAR
    assert element.needs_direct_write
