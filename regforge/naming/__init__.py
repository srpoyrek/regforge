"""Hardware names shared by extraction, validation and output targets."""

from .collision import NameScope
from .device.cpu import CpuNaming
from .device.device import DeviceNaming
from .device.peripheral.alternate_set import AlternateSetNaming, union_naming
from .device.peripheral.cluster.cluster import ClusterNaming
from .device.peripheral.dim import DimNaming
from .device.peripheral.family import FamilyNaming
from .device.peripheral.interrupt import InterruptNaming
from .device.peripheral.peripheral import PeripheralNaming
from .device.peripheral.register.field.enum_set.enum_set import EnumSetNaming
from .device.peripheral.register.field.enum_set.enumerated_value import EnumeratedValueNaming
from .device.peripheral.register.field.field import FieldNaming
from .device.peripheral.register.register import RegisterNaming
from .identifier import Identifier

__all__ = [
    "NameScope",
    "CpuNaming",
    "DeviceNaming",
    "AlternateSetNaming",
    "union_naming",
    "ClusterNaming",
    "DimNaming",
    "FamilyNaming",
    "InterruptNaming",
    "PeripheralNaming",
    "EnumSetNaming",
    "EnumeratedValueNaming",
    "FieldNaming",
    "RegisterNaming",
    "Identifier",
]
