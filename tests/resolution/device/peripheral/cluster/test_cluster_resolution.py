"""Cluster expansion uses offsets relative to the parent."""

from regforge.ir import Cluster, Device, Dim, Peripheral, Register
from regforge.resolution import expand_dim
from regforge.traversal import walk_registers


def test_nested_cluster_copies_have_independent_registers():
    sub = Cluster("CH%s", 4, dim=Dim(2, 8), registers=[Register("R", 2)])
    root = Cluster("BANK", 0x20, clusters=[sub])
    peripheral = Peripheral("DMA", 0x100, clusters=[root])
    device = Device("Chip", peripherals=[peripheral])
    assert not expand_dim(device)
    first, second = walk_registers(device.peripherals[0])
    assert (first.path, first.address) == ("DMA.BANK.CH0.R", 0x126)
    assert (second.path, second.address) == ("DMA.BANK.CH1.R", 0x12E)
    assert first.register is not second.register
