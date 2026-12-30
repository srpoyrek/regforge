"""HTML preserves hardware and display names while allocating unique links."""

from regforge.ir import Register
from regforge.writers.html.naming import HtmlNaming


def test_duplicate_links_skip_a_suffix_already_in_use():
    names = HtmlNaming()
    registers = [Register(name, i * 4) for i, name in enumerate(("A B", "A_B:2", "A_B"))]
    for register in registers:
        names.assign(register, "P", register.name)
    assert list(names.targets.values()) == ["P.A_B", "P.A_B:2", "P.A_B:3"]
    assert registers[0].name == "A B"


def test_labels_and_alternate_views_preserve_the_cluster_path():
    register = Register("DR", 0, display_name="Data")
    assert HtmlNaming.register_label("CH.DR", register) == ("CH.DR", "Data")
    assert HtmlNaming.sibling("CH.DR", "RX") == "CH.RX"
    assert HtmlNaming.sibling("DR", "RX") == "RX"
