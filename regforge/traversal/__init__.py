"""Hardware paths and offsets shared by resolution, checks and writers."""

from .block import BlockSite, walk_blocks
from .register import RegisterSite, registers_in, walk_registers

__all__ = ["BlockSite", "RegisterSite", "registers_in", "walk_blocks", "walk_registers"]
