from regforge.naming import PeripheralNaming


def test_group_and_type_requests_are_independent():
    assert PeripheralNaming.group("Timers", "PWM_%s") == "Timers"
    assert PeripheralNaming.group(None, "PWM_%s") == "PWM"
    assert PeripheralNaming.request("Channel", "Port") == "Channel"
    assert PeripheralNaming.request(None, "Port") == "Port"
