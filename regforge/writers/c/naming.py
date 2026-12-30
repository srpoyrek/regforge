"""C identifiers and collision checks for one device."""

from __future__ import annotations

from collections.abc import Callable

from regforge.families import Family, group_families
from regforge.ir import Device, EnumUsage, Field, Peripheral
from regforge.naming import Identifier, NameScope
from regforge.writers.base import EmitError
from regforge.writers.c.convention import CConvention


def _alias_map(
    families: list[Family], key: Callable[[str], str] = str.lower
) -> dict[int, list[Peripheral]]:
    """An instance alias yields to a family and to every earlier alias."""
    taken = NameScope((family.name for family in families), key=key)
    return {id(family): [p for p in family.instances if taken.claim(p.name)] for family in families}


class CNaming:
    """Use the same spelling for declarations, references and conflict checks."""

    def __init__(self, device: Device, convention: CConvention) -> None:
        self.style = convention
        self.prefix = device.header_prefix or ""
        self.device_macro = convention.macro(device.name)
        self.guard = f"REGFORGE_{self.device_macro}_H"
        namespace = self.prefix or device.name + "_"
        self.helper_prefix = convention.helper_prefix(namespace)
        self.bank_prefix = convention.macro(namespace)
        self.irq_type = convention.irq_type(self.prefix)

    def irq(self, name: str, *, vector: bool = False) -> str:
        return self.style.irq(self.prefix, name, vector=vector)

    def instance(self, name: str) -> str:
        return self.prefix + self.style.macro(name)

    def macro(self, parent: str, name: str) -> str:
        return f"{parent}_{self.style.macro(name)}"

    def enum_constants(self, stem: str, field: Field) -> list[tuple[str, int]]:
        """Disambiguate conflicting constants by direction or, within one direction, by value."""
        entries = [
            (group.usage, name, value)
            for group in field.populated_enum_sets
            for name, value in group.constants
        ]
        values: dict[str, set[int]] = {}
        by_usage: dict[tuple[str, EnumUsage], set[int]] = {}
        for usage, name, value in entries:
            plain = self.macro(stem, name)
            values.setdefault(plain, set()).add(value)
            by_usage.setdefault((plain, usage), set()).add(value)

        emitted: dict[str, int] = {}
        for usage, name, value in entries:
            plain = self.macro(stem, name)
            symbol = plain
            if len(values[plain]) > 1:
                if len(by_usage[plain, usage]) > 1 or usage is EnumUsage.READ_WRITE:
                    symbol = self.macro(stem, f"{name}_VALUE_{value}")
                else:
                    symbol = self.macro(stem, f"{usage.value}_{name}")
                if symbol in values:
                    raise EmitError(f"{stem}: ambiguous C macro {symbol}")
            if symbol in emitted and emitted[symbol] != value:
                raise EmitError(f"{stem}: conflicting values for C macro {symbol}")
            emitted[symbol] = value
        return list(emitted.items())

    def accessor(self, instance: str, path: Identifier) -> str:
        return self.macro(instance, "_".join(path.parts))

    def type_base(self, name: str) -> str:
        return self.style.type_stem(self.prefix) + self.style.type_stem(name)

    def typedef(self, name: str) -> str:
        return self.style.typedef(self.type_base(name))

    def families(self, device: Device) -> list[Family]:
        return group_families(device, type_key=self.style.type_stem)

    def aliases(self, families: list[Family]) -> dict[int, list[Peripheral]]:
        return _alias_map(families, self.typedef)

    def type_scope(self, families: list[Family], aliases: dict[int, list[Peripheral]]) -> NameScope:
        bases = [self.type_base(family.name) for family in families]
        bases.extend(self.type_base(p.name) for group in aliases.values() for p in group)
        return NameScope(bases, key=self.style.typedef)

    def cluster_base(self, parent: str, wanted: str) -> str:
        return f"{parent}_{self.style.type_stem(wanted)}"

    def cluster(self, scope: NameScope, parent: str, wanted: str, member: str) -> str:
        """Try the requested stem and the member before numbering the request."""
        preferred = self.cluster_base(parent, wanted)
        if scope.claim(preferred):
            return preferred
        fallback = self.cluster_base(parent, member)
        return fallback if scope.claim(fallback) else scope.allocate(preferred)

    def index(self, array: str, used: list[str]) -> str:
        """Keep nested array parameters distinct in a single macro."""
        number = 1
        candidate = self.style.parameter(array)
        while candidate in used:
            if number > len(used):
                raise EmitError(f"{array}: C convention repeats the parameter {candidate}")
            number += 1
            candidate = self.style.parameter(array, number)
        used.append(candidate)
        return candidate

    @staticmethod
    def member(scope: NameScope, parent: str, name: str) -> str:
        if not scope.claim(name):
            raise EmitError(f"{parent}: duplicate C member {name}")
        return name

    def check_accessors(self, families: list[Family], accessors: dict[int, list[dict]]) -> None:
        """Reject ambiguous instance and register macros after joining paths."""
        owners: dict[str, str] = {}

        def claim(symbol: str, path: str) -> None:
            if symbol in owners:
                raise EmitError(f"{path}: C macro {symbol} already names {owners[symbol]}")
            owners[symbol] = path

        for family in families:
            for instance in family.instances:
                stem = self.instance(instance.name)
                claim(stem, instance.name)
                claim(stem + "_BASE", f"the base address of {instance.name}")
                for item in accessors[id(family)]:
                    claim(self.accessor(stem, item["name"]), f"{instance.name}.{item['label']}")
