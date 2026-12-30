"""Memory layout and compatibility exports for geometry functions."""

from ..geometry import ADDRESS_LIMIT as ADDRESS_LIMIT
from ..geometry import BITS_PER_BYTE as BITS_PER_BYTE
from ..geometry import cluster_element_units as cluster_element_units
from ..geometry import cluster_span_bytes as cluster_span_bytes
from ..geometry import cluster_span_units as cluster_span_units
from ..geometry import peripheral_end_bytes as peripheral_end_bytes
from ..geometry import register_span_bytes as register_span_bytes
from ..geometry import register_span_units as register_span_units
from ..geometry import registers_end as registers_end
from ..geometry import units_to_bytes as units_to_bytes
from ..naming import union_naming as union_naming
from .block import cluster_element_bytes as cluster_element_bytes
from .block import cluster_layout as cluster_layout
from .block import peripheral_layout as peripheral_layout
from .entry import LayoutEntry as LayoutEntry
from .error import LayoutError as LayoutError
from .footprint import asserted_struct_size as asserted_struct_size
from .footprint import struct_block as struct_block
