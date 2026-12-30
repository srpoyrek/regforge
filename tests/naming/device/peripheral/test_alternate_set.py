from regforge.naming import AlternateSetNaming


def test_reserve_declared_spellings_and_previously_allocated_views():
    names = AlternateSetNaming(["DR", "DR_Cal", "DR_CAL_2"], [])
    assert names.view("DR", "Cal") == "DR_Cal_3"
    assert names.view("DR", "Cal") == "DR_Cal_4"


def test_clusters_occupy_final_names_but_only_registers_get_affixes():
    names = AlternateSetNaming(["DR", "DR_Cal"], ["P_DR_CAL_2_REG"], "P_", "_REG")
    assert names.view("DR", "Cal") == "DR_Cal_3"
    names = AlternateSetNaming(["DR"], ["DR_Cal"], "P_")
    assert names.view("DR", "Cal") == "DR_Cal"
