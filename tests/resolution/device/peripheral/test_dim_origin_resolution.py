"""Check the source, index and substitution recorded on an expanded element."""

import pytest

from regforge.ir import Dim, DimOrigin
from regforge.resolution import DimOriginResolution


@pytest.mark.parametrize(
    ("origin", "message"),
    [
        (DimOrigin("", Dim(2, 4), 0, "0"), "missing template"),
        (DimOrigin("R%s", Dim(2, 4), 0, "0", -1), "negative source position"),
        (DimOrigin("R%s", Dim(2, None), 0, "0"), "incomplete"),
        (DimOrigin("R%s", Dim(2, 4, array=True), 0, "0"), "kept array"),
        (DimOrigin("R%s", Dim(2, 4), -1, "0"), "outside"),
        (DimOrigin("R%s", Dim(2, 4), 2, "2"), "outside"),
        (DimOrigin("R%s", Dim(2, 4, ["A", "B"]), 1, "A"), "expected 'B'"),
    ],
)
def test_an_impossible_origin_names_the_copy(origin, message):
    (finding,) = DimOriginResolution(origin, "P.R").findings()
    assert "P.R" in finding.message and message in finding.message


def test_effective_labels_may_differ_from_the_original_vendor_text():
    origin = DimOrigin("R%s", Dim(2, 4, ["a b", "B"]), 0, "a_b")
    assert not DimOriginResolution(origin, "P.Ra_b").findings()
