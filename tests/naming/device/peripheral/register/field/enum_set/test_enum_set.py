from regforge.ir import EnumSet
from regforge.naming import EnumSetNaming


def test_anonymous_set_can_still_have_a_vendor_type_hint():
    group = EnumSet(header_enum_name="Options")
    assert EnumSetNaming.requested(group) == "Options"
    assert EnumSetNaming.label(group) == f"the {group.usage.value} set"
    group.name = "Mode"
    assert EnumSetNaming.label(group) == EnumSetNaming.requested(group) == "Mode"
