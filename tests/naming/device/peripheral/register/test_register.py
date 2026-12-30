from regforge.naming import RegisterNaming


def test_affixes_and_display_names_are_separate():
    assert RegisterNaming.affix("CTRL", "DMA_", "_REG") == "DMA_CTRL_REG"
    assert RegisterNaming.display("Channel %s", "B") == "Channel B"
    assert RegisterNaming.display("Queue[%s]") == "Queue"
