from regforge.naming import CpuNaming


def test_core_lookup_ignores_case_and_whitespace():
    assert CpuNaming.lookup(" cm4 ") == "CM4"
