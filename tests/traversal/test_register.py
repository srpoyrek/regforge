"""Register paths, addresses and identity across views."""

from regforge.ir import AlternateSet, Cluster, Field, Peripheral, Register
from regforge.traversal import walk_registers


def test_nested_views_keep_their_parent_and_paths():
    a, b = Register("CTRL", 4), Register("STATUS", 4)
    group = AlternateSet((a, b))
    ch = Cluster("CH", 0x10, alternate_sets=[group])
    dma = Peripheral("DMA", 0x100, registers=[Register("ID", 0)], clusters=[ch])
    root, first, second = walk_registers(dma)
    assert root.path == "DMA.ID" and not root.alternates
    assert first.parent is ch and first.register is a
    assert first.field_path(Field("EN", 0, 1)) == "DMA.CH.CTRL.EN"
    assert str(first.relative) == "CH.CTRL"
    assert first.offset == second.offset == 0x14
    assert first.address == second.address == 0x114
    assert first.alternates == (b,) and second.alternates == (a,)
    assert first.alternate_set is second.alternate_set is group


def test_equal_registers_still_have_distinct_identities():
    a, b = Register("R", 0), Register("R", 0)
    p = Peripheral("P", 0, alternate_sets=[AlternateSet((a, b))])
    first, second = walk_registers(p)
    assert first.alternates[0] is b
    assert second.alternates[0] is a
