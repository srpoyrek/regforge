"""Default C spelling rules, independent of hardware names and layout."""


class CConvention:
    """Override a spelling rule to use another convention in the Python writer."""

    def macro(self, name: str) -> str:
        """Format a hardware name inside a macro, preserving the device prefix separately."""
        return name.upper()

    def position(self, field: str) -> str:
        return f"{field}_Pos"

    def mask(self, field: str) -> str:
        return f"{field}_Msk"

    def type_stem(self, name: str) -> str:
        return name.lower()

    def typedef(self, stem: str) -> str:
        return f"{stem}_t"

    def parameter(self, array: str, number: int = 1) -> str:
        suffix = str(number) if number > 1 else ""
        return f"{array.lower()}{suffix}_index"

    def helper_prefix(self, namespace: str) -> str:
        return namespace.lower()

    def irq_type(self, prefix: str) -> str:
        return f"{prefix.lower()}irqn_e"

    def irq(self, prefix: str, name: str, *, vector: bool) -> str:
        return f"{prefix}{name}_IRQ" + ("n" if vector else "")
