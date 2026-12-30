"""The source and label of a single expanded member."""

from regforge.ir import DimOrigin
from regforge.writers.html.context import LeafHtml


class DimOriginHtml(LeafHtml):
    """Describe the copy in human numbering while preserving its vendor label."""

    def note(self, origin: DimOrigin) -> str:
        """Numeric labels that repeat the index need no extra text."""
        text = f"copy {origin.index + 1} of {origin.count} of {origin.template}"
        if origin.label != str(origin.index):
            text += f" (label {origin.label})"
        return text
