"""Validation of the resolved device and individual hardware elements."""

from regforge.validation.checks import ALL_CHECKS as ALL_CHECKS
from regforge.validation.checks import check_element_rules as check_element_rules
from regforge.validation.checks import run_checks as run_checks
from regforge.validation.collector import collect as collect
from regforge.validation.collision import CollisionValidation as CollisionValidation
from regforge.validation.device.access import AccessValidation as AccessValidation
from regforge.validation.device.device import check_address_math as check_address_math
from regforge.validation.device.peripheral.address_block import (
    check_address_blocks as check_address_blocks,
)
from regforge.validation.device.peripheral.address_block import (
    check_peripheral_overlap as check_peripheral_overlap,
)
from regforge.validation.device.peripheral.address_block import (
    check_unowned_gaps as check_unowned_gaps,
)
from regforge.validation.device.peripheral.alternate_set import (
    check_alternate_registers as check_alternate_registers,
)
from regforge.validation.device.peripheral.array_group import (
    ArrayGroupValidation as ArrayGroupValidation,
)
from regforge.validation.device.peripheral.dim_origin import (
    DimOriginValidation as DimOriginValidation,
)
from regforge.validation.device.peripheral.interrupt import (
    check_derived_interrupts as check_derived_interrupts,
)
from regforge.validation.device.peripheral.peripheral import (
    check_derived_chains as check_derived_chains,
)
from regforge.validation.device.peripheral.peripheral import (
    check_group_divergence as check_group_divergence,
)
from regforge.validation.device.peripheral.register.bit import BitValidation as BitValidation
from regforge.validation.device.peripheral.register.data_type import (
    DataTypeValidation as DataTypeValidation,
)
from regforge.validation.device.peripheral.register.field.enum_set.enum_set import (
    EnumSetValidation as EnumSetValidation,
)
from regforge.validation.device.peripheral.register.field.enum_set.enum_usage import (
    EnumUsageValidation as EnumUsageValidation,
)
from regforge.validation.device.peripheral.register.field.enum_set.enumerated_value import (
    EnumeratedValueValidation as EnumeratedValueValidation,
)
from regforge.validation.device.peripheral.register.field.field import (
    FieldValidation as FieldValidation,
)
from regforge.validation.device.peripheral.register.modified_write_values import (
    ModifiedWriteValuesValidation as ModifiedWriteValuesValidation,
)
from regforge.validation.device.peripheral.register.read_action import (
    ReadActionValidation as ReadActionValidation,
)
from regforge.validation.device.peripheral.register.register import (
    RegisterValidation as RegisterValidation,
)
from regforge.validation.device.peripheral.register.write_constraint import (
    WriteConstraintValidation as WriteConstraintValidation,
)
from regforge.validation.names import check_names as check_names
from regforge.validation.overlap import Collision as Collision
