"""Enumerated values in the C header: a constant for each plain number, none for the rest."""

import pytest

from regforge.ir import Device, EnumeratedValue, EnumSet, EnumUsage, Field, Peripheral, Register
from regforge.resolution import expand_dim, resolve_defaults, resolve_derived
from regforge.writers.base import EmitError
from regforge.writers.c import CConvention, CWriter


def _header(values):
    field = Field("MODE", 0, 3, enum_sets=[EnumSet(values)])
    register = Register("R", 0x0, size=32, fields=[field])
    device = Device(name="D", peripherals=[Peripheral("P", 0x40000000, registers=[register])])
    expand_dim(device)
    resolve_derived(device)
    resolve_defaults(device)
    return CWriter().render(device)


def test_a_plain_number_gets_a_constant():
    assert "_MODE_OFF (0U)" in _header([EnumeratedValue("OFF", 0), EnumeratedValue("ON", 1)])


def test_a_catch_all_entry_gets_no_constant():
    header = _header([EnumeratedValue("OFF", 0), EnumeratedValue("OTHERS", None, is_default=True)])
    assert "_MODE_OFF (0U)" in header
    assert "_MODE_OTHERS" not in header and "None" not in header


def test_a_pattern_gets_no_constant():
    header = _header([EnumeratedValue("OFF", 0), EnumeratedValue("BUSY", 0b100, dont_care=0b011)])
    assert "_MODE_OFF (0U)" in header and "_MODE_BUSY" not in header


def _directions(read, write, convention=None):
    groups = [EnumSet(read, usage=EnumUsage.READ), EnumSet(write, usage=EnumUsage.WRITE)]
    field = Field("MODE", 0, 3, enum_sets=groups)
    register = Register("CTRL", 0, size=32, fields=[field])
    device = Device("Chip", peripherals=[Peripheral("ADC", 0, registers=[register])])
    resolve_defaults(device)
    return CWriter(convention).render(device)


def test_different_values_get_read_and_write_macros():
    header = _directions([EnumeratedValue("ON", 0)], [EnumeratedValue("ON", 1)])
    assert "#define ADC_CTRL_MODE_READ_ON (0U)" in header
    assert "#define ADC_CTRL_MODE_WRITE_ON (1U)" in header
    assert "#define ADC_CTRL_MODE_ON " not in header


def test_same_value_in_both_directions_emits_one_macro():
    header = _directions([EnumeratedValue("ON", 1)], [EnumeratedValue("ON", 1)])
    assert header.count("#define ADC_CTRL_MODE_ON (1U)") == 1


def test_macro_collisions_are_checked_after_applying_the_c_convention():
    class Lower(CConvention):
        def macro(self, name):
            return name.lower()

    header = _directions([EnumeratedValue("On", 1)], [EnumeratedValue("ON", 0)], Lower())
    assert "#define adc_ctrl_mode_read_on (1U)" in header
    assert "#define adc_ctrl_mode_write_on (0U)" in header


def test_ambiguous_qualified_name_is_refused():
    with pytest.raises(EmitError, match="ADC_CTRL_MODE_READ_ON"):
        _directions(
            [EnumeratedValue("ON", 0), EnumeratedValue("READ_ON", 2)],
            [EnumeratedValue("ON", 1)],
        )


def test_conflicting_values_in_one_direction_use_numeric_suffixes():
    header = _directions([EnumeratedValue("ON", 0), EnumeratedValue("ON", 1)], [])
    assert "#define ADC_CTRL_MODE_ON_VALUE_0 (0U)" in header
    assert "#define ADC_CTRL_MODE_ON_VALUE_1 (1U)" in header
    assert "#define ADC_CTRL_MODE_ON " not in header
