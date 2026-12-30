"""Public hardware, conversion and I/O APIs for Regforge."""

from __future__ import annotations

from .diagnostics import Finding, Severity
from .ir import Access, Cluster, Cpu, Device, Dim, EnumeratedValue, Field, Peripheral, Register
from .pipeline import Conversion, convert, prepare_device
from .provenance import PatchRef, Provenance, build_provenance
from .readers import available_readers, get_reader, reader_for_path
from .resolution import resolve_defaults
from .validation import check_address_math
from .writers import available_writers, get_writer, writer_for_path

__version__ = "0.0.1"

__all__ = [
    "Conversion",
    "convert",
    "prepare_device",
    "Device",
    "Cpu",
    "Peripheral",
    "Cluster",
    "Register",
    "Field",
    "EnumeratedValue",
    "Access",
    "Dim",
    "resolve_defaults",
    "Provenance",
    "PatchRef",
    "build_provenance",
    "check_address_math",
    "Finding",
    "Severity",
    "get_reader",
    "reader_for_path",
    "available_readers",
    "get_writer",
    "writer_for_path",
    "available_writers",
    "__version__",
]
