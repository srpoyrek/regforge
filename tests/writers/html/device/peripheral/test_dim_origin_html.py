"""Human numbering and SVD labels in expanded copy notes."""

from regforge.ir import Dim, DimOrigin
from regforge.writers.html.device.peripheral.dim_origin import DimOriginHtml


def test_a_named_copy_shows_its_index_and_label():
    origin = DimOrigin("PWM%s", Dim(2, 0x100, ["A", "B"]), 1, "B")
    assert DimOriginHtml().note(origin) == "copy 2 of 2 of PWM%s (label B)"


def test_default_labels_do_not_repeat_the_copy_index():
    assert DimOriginHtml().note(DimOrigin("R%s", Dim(2, 4), 0, "0")) == "copy 1 of 2 of R%s"
