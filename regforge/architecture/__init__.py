"""Processor capabilities and controller definitions."""

from .controller import CORE_CONTROLLERS as CORE_CONTROLLERS
from .controller import InterruptController as InterruptController
from .controller import controller_for as controller_for
from .controller import is_cortex_m as is_cortex_m
from .nvic import NVIC_REGISTER_BANKS as NVIC_REGISTER_BANKS
