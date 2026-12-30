from regforge.naming import InterruptNaming


def test_spelling_does_not_decide_which_copy_gets_a_vector():
    assert InterruptNaming.for_copy("TIMER", "B") == "TIMER"
    assert InterruptNaming.for_copy("TIM%s_UP", "B") == "TIMB_UP"
