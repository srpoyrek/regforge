"""Map registers and alternate views onto linear storage slots."""

from __future__ import annotations

from regforge.geometry import element_bytes, units_to_bytes
from regforge.ir import Register
from regforge.naming import union_naming

from .entry import LayoutEntry
from .error import LayoutError


def register_slots(where: str, register: Register, address_unit_bits: int) -> list[LayoutEntry]:
    """A register's slot, or one slot per element for an array that is not packed."""
    offset = units_to_bytes(register.address_offset, address_unit_bits)
    element = element_bytes(register)
    if register.dim is None:
        return [
            LayoutEntry(offset=offset, register=register, element_bytes=element, size_bytes=element)
        ]
    count = register.dim.length
    stride = units_to_bytes(register.dim.stride, address_unit_bits)
    if stride < element:
        raise LayoutError(
            f"{where}.{register.name}[{count}]: stride {stride} byte(s) is smaller than the "
            f"element size {element} -- the elements overlap"
        )
    if stride == element:
        return [
            LayoutEntry(
                offset=offset,
                register=register,
                element_bytes=element,
                size_bytes=element * count,
                count=count,
            )
        ]
    return [
        LayoutEntry(
            offset=offset + index * stride,
            register=register,
            element_bytes=element,
            size_bytes=element,
            name=f"{register.name}{index}",
            index=index,
        )
        for index in range(count)
    ]


def union_slots(
    where: str, views: list[Register], address_unit_bits: int, siblings: set[str]
) -> list[LayoutEntry]:
    """One union slot for the views of one word, or one per element when unpacked."""
    name, members, _ = union_naming(views, siblings)
    element = max(element_bytes(view) for view in views)
    primary = views[0]
    offset = units_to_bytes(primary.address_offset, address_unit_bits)
    if primary.dim is None:
        return [
            LayoutEntry(
                offset=offset,
                register=None,
                element_bytes=element,
                size_bytes=element,
                views=tuple(views),
                view_names=members,
                union=name,
            )
        ]
    count = primary.dim.length
    stride = units_to_bytes(primary.dim.stride, address_unit_bits)
    if stride < element:
        raise LayoutError(
            f"{where}.{name}[{count}]: stride {stride} byte(s) is smaller than the widest "
            f"view ({element}) -- the elements overlap"
        )
    if stride == element:
        return [
            LayoutEntry(
                offset=offset,
                register=None,
                element_bytes=element,
                size_bytes=element * count,
                count=count,
                views=tuple(views),
                view_names=members,
                union=name,
            )
        ]
    return [
        LayoutEntry(
            offset=offset + index * stride,
            register=None,
            element_bytes=element,
            size_bytes=element,
            name=f"{name}{index}",
            index=index,
            views=tuple(views),
            view_names=members,
            union=name,
        )
        for index in range(count)
    ]
