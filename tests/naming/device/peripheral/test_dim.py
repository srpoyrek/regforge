from regforge.naming import DimNaming


def test_array_stems_and_copy_names():
    assert DimNaming.stem("PWM_%s") == "PWM"
    assert DimNaming.bare("CC[%s]") == "CC"
    assert DimNaming.expand("R%s_%s", "A") == "RA_A"
    assert DimNaming.matches("CC", "CC[%s]")
    assert DimNaming.matches("CH0_RX", "CH%s_RX", expanded_from="CH%s_RX")
    assert not DimNaming.matches("CH0_TX", "CH%s_RX")


def test_invalid_labels_have_a_deterministic_fallback():
    assert DimNaming.valid_label("CH_0")
    assert not DimNaming.valid_label("RX-1")
    assert DimNaming.clean_label("RX-1", 0) == "RX_1"
    assert DimNaming.clean_label("!", 2) == "2"


def test_placeholder_spelling_is_independent_of_expansion_policy():
    assert DimNaming.array_name("CC[%s]") == "CC"
    assert DimNaming.copy_pattern("UART[%s]") == "UART%s"
    assert DimNaming.copy_pattern("CH") == "CH%s"
    assert DimNaming.copy_pattern("CH%s") == "CH%s"


def test_only_the_actual_declaration_matches_a_template_reference():
    assert not DimNaming.matches("RESETS", "R%s")
    assert not DimNaming.matches("R0", "R%s", expanded_from="R0%s")
    assert DimNaming.matches("R0", "R0", expanded_from="R%s")
    assert DimNaming.matches("R0_0", "R%s_%s", expanded_from="R%s_%s")
    assert DimNaming.matches("P0", "P[%s]", expanded_from="P[%s]")
