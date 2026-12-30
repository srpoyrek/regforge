"""Resolution assigns interrupts without changing the source declaration."""

from regforge.ir import Interrupt
from regforge.resolution import InterruptResolution


def test_only_the_first_instance_receives_a_fixed_vector():
    irq = Interrupt("WAKE", 5)
    rule = InterruptResolution(irq, "UART%s", ["A", "B"])
    assert rule.applies_to(0) and not rule.applies_to(1)
    assert "attached to UARTA only" in rule.findings()[0].message
    assert not InterruptResolution(irq, "UART%s", ["A"]).findings()


def test_templated_vectors_belong_to_each_copy():
    irq = Interrupt("TIM%s_UP", 12)
    rule = InterruptResolution(irq, "TIM%s", ["A", "B"])
    assert rule.applies_to(0) and rule.applies_to(1)
    assert not rule.findings()
    assert irq.name == "TIM%s_UP"
