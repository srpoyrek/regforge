"""Address units convert to bytes before layout."""

import pytest

from regforge.geometry import units_to_bytes


@pytest.mark.parametrize(("bits", "expected"), [(8, 5), (16, 10), (32, 20)])
def test_address_steps(bits, expected):
    assert units_to_bytes(5, bits) == expected
