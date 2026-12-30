"""A family identifies its defining instance."""

from regforge.families import Family, group_families
from regforge.ir import Device, Peripheral


def test_family_preserves_instance_identity():
    p = Peripheral("PORT", 0)
    (family,) = group_families(Device("D", peripherals=[p]))
    assert isinstance(family, Family)
    assert family.type_source is p and family.instances[0] is p
