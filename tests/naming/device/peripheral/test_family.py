from regforge.ir import Peripheral
from regforge.naming import FamilyNaming


def test_use_the_base_group_and_the_instances_own_type_request():
    root = Peripheral("UART0", 0, group_name="UART")
    child = Peripheral("UART1", 4, derived_from="UART0", header_struct_name="Serial")
    key = FamilyNaming.key(child, {root.name: root, child.name: child})
    assert key == "UART"
    assert FamilyNaming.requested(child, key) == "Serial"
    assert FamilyNaming.requested(root, key) == key


def test_namesake_can_be_the_second_member_of_a_group():
    groups = [[Peripheral("A", 0)], [Peripheral("B", 4), Peripheral("Tim", 8)]]
    assert FamilyNaming.keeper(groups, "TIM") == 1
    assert FamilyNaming.keeper(groups, "UART") == 0
