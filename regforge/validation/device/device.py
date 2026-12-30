"""Address arithmetic across the device."""

from __future__ import annotations

from regforge.diagnostics import Finding, Severity
from regforge.geometry import (
    ADDRESS_LIMIT,
    cluster_element_units,
    peripheral_end_bytes,
)
from regforge.ir import Cluster, Device, Peripheral, Register
from regforge.traversal import walk_blocks, walk_registers


def _is_power_of_two(value: int) -> bool:
    """True for 8, 16, 32, 64, 128, ... -- any valid bit width, now or future."""
    return value > 0 and (value & (value - 1)) == 0


def check_address_math(device: Device) -> list[Finding]:
    """Check that address units, bus width, register sizes and array strides agree."""
    findings: list[Finding] = []
    unit_bits = device.address_unit_bits
    bus_width = device.bus_width

    if not _is_power_of_two(unit_bits):
        findings.append(
            Finding(
                Severity.WARNING,
                f"addressUnitBits={unit_bits} is not a power of two "
                "-- likely a vendor-file typo",
            )
        )
    if bus_width < unit_bits:
        findings.append(
            Finding(
                Severity.ERROR,
                f"width={bus_width} < addressUnitBits={unit_bits}: "
                "the bus is narrower than a single address unit",
            )
        )
    elif bus_width % unit_bits != 0:
        findings.append(
            Finding(
                Severity.ERROR,
                f"width={bus_width} is not a multiple of addressUnitBits={unit_bits}: "
                "the bus cannot make whole-unit accesses",
            )
        )

    for peripheral in device.peripherals:
        for site in walk_blocks(peripheral):
            cluster = site.owner
            if not isinstance(cluster, Cluster) or cluster.dim is None:
                continue
            path = site.path
            contents = cluster_element_units(cluster, unit_bits)
            if cluster.dim.copies_overlap(contents):
                findings.append(
                    Finding(
                        Severity.ERROR,
                        f"{path}[{cluster.dim.length}]: stride {cluster.dim.stride} address "
                        f"unit(s) is smaller than the cluster's contents ({contents}) -- "
                        "the array's elements overlap",
                    )
                )
        for entry in walk_registers(peripheral):
            name, offset, register = entry.path, entry.offset, entry.register
            for field_ in register.fields:
                if field_.dim is not None and field_.dim.copies_overlap(field_.bit_width):
                    findings.append(
                        Finding(
                            Severity.ERROR,
                            f"{name}.{field_.name}[{field_.dim.length}]: increment "
                            f"{field_.dim.stride} bit(s) is smaller than the "
                            f"{field_.bit_width}-bit field -- the array's elements overlap",
                        )
                    )
            if register.size is None:
                continue  # size checks need a resolved size; nothing to check here
            if register.size > bus_width:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{name}: register size {register.size} > bus width {bus_width} "
                        "-- a multi-access register, or a vendor error",
                    )
                )
            if register.size % unit_bits != 0:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{name}: register size {register.size} is not a whole number "
                        f"of address units ({unit_bits})",
                    )
                )
            units_per_register = register.size_in_units(unit_bits)
            if units_per_register and offset % units_per_register != 0:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        f"{name}: offset {offset:#x} is misaligned "
                        f"for a {register.size}-bit register",
                    )
                )
            if register.dim is not None:
                stride = register.dim.stride
                count = register.dim.length
                if register.dim.copies_overlap(units_per_register):
                    findings.append(
                        Finding(
                            Severity.ERROR,
                            f"{name}[{count}]: stride {stride} address unit(s) is smaller "
                            f"than the {register.size}-bit element -- the array's "
                            "elements overlap",
                        )
                    )
                elif stride > units_per_register and register.dim.array:
                    findings.append(
                        Finding(
                            Severity.WARNING,
                            f"{name}[{count}]: array stride {stride} address unit(s) != "
                            f"element size {units_per_register} -- "
                            f"{stride - units_per_register} address unit(s) of padding "
                            "between consecutive elements",
                        )
                    )
        # regforge assumes 32-bit addresses: a peripheral reaching past them is a
        # contradiction for every writer that emits 32-bit literals.
        end = peripheral_end_bytes(peripheral, unit_bits)
        if end > ADDRESS_LIMIT:
            findings.append(
                Finding(
                    Severity.ERROR,
                    f"{peripheral.name}: reaches {end:#x}, past the 32-bit address space"
                    f"{_origin(peripheral)}",
                )
            )
    return findings


def _origin(element: Peripheral | Cluster | Register) -> str:
    """A note naming the ``<dim>`` template a copy came from, or nothing."""
    if element.expanded_from is None:
        return ""
    return f" (a copy expanded from {element.expanded_from})"
