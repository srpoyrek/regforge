"""Propagate device defaults down to individual registers and fields."""

from __future__ import annotations

import copy
from typing import NamedTuple

from regforge.ir import (
    Access,
    Cluster,
    Device,
    Register,
)
from regforge.naming import (
    Identifier,
)
from regforge.resolution.inheritance import _first


class _Defaults(NamedTuple):
    """The register-property values one level hands down to the next."""

    size: int | None
    access: Access | None
    reset_value: int | None
    reset_mask: int | None


def _narrow(
    size: int | None,
    access: Access | None,
    reset_value: int | None,
    reset_mask: int | None,
    inherited: _Defaults,
) -> _Defaults:
    """One level's own declarations over what it inherits."""
    return _Defaults(
        _first(size, inherited.size),
        _first(access, inherited.access),
        _first(reset_value, inherited.reset_value),
        _first(reset_mask, inherited.reset_mask),
    )


def _resolve_registers(
    registers: list[Register], where: str, inherited: _Defaults, warnings: list[str]
) -> None:
    for register in registers:
        register.size = _first(register.size, inherited.size)
        register.reset_value = _first(register.reset_value, inherited.reset_value)
        register.reset_mask = _first(register.reset_mask, inherited.reset_mask)

        access = _first(register.access, inherited.access)
        if access is None:
            access = Access.READ_WRITE
            warnings.append(
                f"{where}.{register.name}: access unspecified at every "
                "level -- defaulting to read-write (unverified)"
            )
        register.access = access

        for field_ in register.fields:
            field_.access = _first(field_.access, register.access)
            if field_.write_constraint is None and register.write_constraint is not None:
                field_.write_constraint = copy.copy(register.write_constraint)


def _resolve_clusters(
    clusters: list[Cluster], where: str, inherited: _Defaults, warnings: list[str]
) -> None:
    for cluster in clusters:
        own = _narrow(
            cluster.default_size,
            cluster.default_access,
            cluster.default_reset_value,
            cluster.default_reset_mask,
            inherited,
        )
        path = str(Identifier((where, cluster.name)))
        _resolve_registers(cluster.registers, path, own, warnings)
        _resolve_clusters(cluster.clusters, path, own, warnings)


def resolve_defaults(device: Device) -> list[str]:
    """Fill inherited size/access/reset values into every register and field."""
    warnings: list[str] = []
    device_defaults = _Defaults(
        _first(device.default_size, device.bus_width),
        device.default_access,
        device.default_reset_value,
        device.default_reset_mask,
    )
    for peripheral in device.peripherals:
        own = _narrow(
            peripheral.default_size,
            peripheral.default_access,
            peripheral.default_reset_value,
            peripheral.default_reset_mask,
            device_defaults,
        )
        _resolve_registers(peripheral.registers, peripheral.name, own, warnings)
        _resolve_clusters(peripheral.clusters, peripheral.name, own, warnings)
    return warnings
