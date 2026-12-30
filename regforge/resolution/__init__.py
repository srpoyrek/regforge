"""Device transformations and compatibility exports for earlier rule names."""

from regforge.resolution.base import Resolution as Resolution
from regforge.resolution.collector import collect as collect
from regforge.resolution.collision import Collision as Collision
from regforge.resolution.collision import CollisionResolution as CollisionResolution
from regforge.resolution.device.access import AccessResolution as AccessResolution
from regforge.resolution.device.peripheral.array_group import (
    ArrayGroupResolution as ArrayGroupResolution,
)
from regforge.resolution.device.peripheral.dim import DimResolution as DimResolution
from regforge.resolution.device.peripheral.dim_origin import (
    DimOriginResolution as DimOriginResolution,
)
from regforge.resolution.device.peripheral.interrupt import (
    InterruptResolution as InterruptResolution,
)
from regforge.resolution.device.peripheral.register.bit import BitResolution as BitResolution
from regforge.resolution.device.peripheral.register.data_type import (
    DataTypeResolution as DataTypeResolution,
)
from regforge.resolution.device.peripheral.register.field.enum_set.enum_set import (
    EnumSetResolution as EnumSetResolution,
)
from regforge.resolution.device.peripheral.register.field.enum_set.enum_usage import (
    EnumUsageResolution as EnumUsageResolution,
)
from regforge.resolution.device.peripheral.register.field.enum_set.enumerated_value import (
    EnumeratedValueResolution as EnumeratedValueResolution,
)
from regforge.resolution.device.peripheral.register.field.field import (
    FieldResolution as FieldResolution,
)
from regforge.resolution.device.peripheral.register.modified_write_values import (
    ModifiedWriteValuesResolution as ModifiedWriteValuesResolution,
)
from regforge.resolution.device.peripheral.register.read_action import (
    ReadActionResolution as ReadActionResolution,
)
from regforge.resolution.device.peripheral.register.register import (
    RegisterResolution as RegisterResolution,
)
from regforge.resolution.device.peripheral.register.write_constraint import (
    WriteConstraintResolution as WriteConstraintResolution,
)
from regforge.resolution.placeholder import is_placeholder_name as is_placeholder_name

from .device.device import resolve_defaults as resolve_defaults
from .device.peripheral.alternate_set import AlternateSetResolution as AlternateSetResolution
from .device.peripheral.alternate_set import resolve_alternates as resolve_alternates
from .device.peripheral.peripheral import apply_name_affixes as apply_name_affixes
from .device.peripheral.peripheral import expand_dim as expand_dim
from .device.peripheral.peripheral import resolve_derived as resolve_derived
