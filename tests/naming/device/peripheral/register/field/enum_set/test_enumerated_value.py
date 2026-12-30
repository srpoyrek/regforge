from regforge.naming import EnumeratedValueNaming


def test_only_real_value_names_compete_in_a_set():
    assert EnumeratedValueNaming.key("Reserved0") is None
    assert EnumeratedValueNaming.key("Run") == "Run"
