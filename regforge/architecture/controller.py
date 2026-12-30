"""Interrupt controllers and CPU capabilities."""

from __future__ import annotations

from enum import Enum

from regforge.ir import Cpu
from regforge.naming import CpuNaming


class InterruptController(Enum):
    """The interrupt controller a CPU core integrates."""

    NVIC = "nvic"  # Arm Cortex-M / SecurCore -- fixed-address, inside the core
    GIC = "gic"  # Arm Cortex-A / Cortex-R
    PLIC = "plic"  # RISC-V platform-level interrupt controller
    CLIC = "clic"  # RISC-V core-local interrupt controller


CORE_CONTROLLERS: dict[str, InterruptController] = {
    # Arm Cortex-M and SecurCore: NVIC at the fixed System Control Space
    # address on every vendor's part.
    "CM0": InterruptController.NVIC,
    "CM0PLUS": InterruptController.NVIC,
    "CM1": InterruptController.NVIC,
    "CM3": InterruptController.NVIC,
    "CM4": InterruptController.NVIC,
    "CM7": InterruptController.NVIC,
    "CM23": InterruptController.NVIC,
    "CM33": InterruptController.NVIC,
    "CM35P": InterruptController.NVIC,
    "CM52": InterruptController.NVIC,
    "CM55": InterruptController.NVIC,
    "CM85": InterruptController.NVIC,
    "SC000": InterruptController.NVIC,
    "SC300": InterruptController.NVIC,
    "ARMV8MML": InterruptController.NVIC,
    "ARMV8MBL": InterruptController.NVIC,
    "ARMV81MML": InterruptController.NVIC,
}


def controller_for(cpu: Cpu | None) -> InterruptController | None:
    """The interrupt controller for ``cpu``, or ``None`` if the core is unknown."""
    if cpu is None or cpu.name is None:
        return None
    return CORE_CONTROLLERS.get(CpuNaming.lookup(cpu.name))


def is_cortex_m(cpu: Cpu | None) -> bool:
    """Whether ``cpu`` is an Arm Cortex-M core (NVIC-based)."""
    return controller_for(cpu) is InterruptController.NVIC
