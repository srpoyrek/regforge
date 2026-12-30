from regforge.naming import DeviceNaming


def test_only_a_missing_name_needs_a_root_label():
    assert DeviceNaming.name("MyChip") == "MyChip"
    assert DeviceNaming.name(None) == "device"
    assert DeviceNaming.name("") == "device"
