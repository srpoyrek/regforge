"""NVIC register banks shared by Cortex-M targets."""

from __future__ import annotations

NVIC_REGISTER_BANKS: tuple[dict, ...] = (
    {"name": "ISER", "address": 0xE000E100, "purpose": "set-enable"},
    {"name": "ICER", "address": 0xE000E180, "purpose": "clear-enable"},
    {"name": "ISPR", "address": 0xE000E200, "purpose": "set-pending"},
    {"name": "ICPR", "address": 0xE000E280, "purpose": "clear-pending"},
    {"name": "IPR", "address": 0xE000E400, "purpose": "priority"},
)
