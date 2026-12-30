"""Stable public imports during the package reorganization."""

import importlib

import pytest

from regforge import diagnostics, geometry, layout, resolution, validation


def test_original_imports_reference_canonical_implementations():
    assert resolution.Resolution is diagnostics.Rule
    assert resolution.collect is validation.collect
    assert resolution.CollisionResolution is validation.CollisionValidation
    assert resolution.Collision is validation.Collision
    for name in (
        "units_to_bytes",
        "cluster_span_units",
        "cluster_span_bytes",
        "register_span_units",
        "register_span_bytes",
        "registers_end",
        "cluster_element_units",
        "peripheral_end_bytes",
    ):
        assert getattr(layout, name) is getattr(geometry, name)


@pytest.mark.parametrize(
    "name",
    [
        "Access",
        "ArrayGroup",
        "DimOrigin",
        "Bit",
        "DataType",
        "EnumSet",
        "EnumUsage",
        "EnumeratedValue",
        "Field",
        "ModifiedWriteValues",
        "ReadAction",
        "Register",
        "WriteConstraint",
    ],
)
def test_legacy_rule_names_and_module_paths_resolve_to_the_new_class(name):
    validator = getattr(validation, name + "Validation")
    assert getattr(resolution, name + "Resolution") is validator
    legacy = importlib.import_module(validator.__module__.replace(".validation.", ".resolution."))
    assert getattr(legacy, name + "Resolution") is validator
