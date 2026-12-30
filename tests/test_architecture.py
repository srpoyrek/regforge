"""Guard hardware module placement, dependency direction and mirrored tests."""

import ast
from pathlib import Path

import pytest

TESTS = Path(__file__).parent
ROOT = TESTS.parent / "regforge"
PACKAGES = (
    "geometry",
    "diagnostics",
    "validation",
    "families",
    "interrupts",
    "architecture",
    "layout",
)
MODULES = sorted(
    path
    for folder in PACKAGES
    for path in (ROOT / folder).rglob("*.py")
    if path.name != "__init__.py"
)


@pytest.mark.parametrize("module", MODULES, ids=lambda path: path.relative_to(ROOT).as_posix())
def test_shared_modules_have_mirrored_tests_and_one_public_class(module):
    relative = module.relative_to(ROOT)
    assert (TESTS / relative.parent / f"test_{module.name}").is_file()
    tree = ast.parse(module.read_text(encoding="utf-8"))
    classes = [
        n.name for n in tree.body if isinstance(n, ast.ClassDef) and not n.name.startswith("_")
    ]
    assert len(classes) <= 1, classes
    if relative.parts[1] == "device":
        assert (ROOT / "ir" / Path(*relative.parts[1:])).is_file()


def _dependencies(path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom):
            if node.module in (None, "regforge"):
                yield from (alias.name for alias in node.names)
            else:
                yield from node.module.split(".")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                yield from alias.name.split(".")


@pytest.mark.parametrize("folder", [*PACKAGES, "resolution", "naming", "traversal", "ir"])
def test_domain_modules_are_independent_of_cli_and_writers(folder):
    forbidden = {"cli", "readers", "writers", "pipeline", "resolve", "check"}
    if folder in {"diagnostics", "geometry", "naming", "traversal", "ir"}:
        forbidden.update({"validation", "resolution", "layout", "families"})
    if folder == "validation":
        forbidden.add("resolution")
    if folder == "naming":
        forbidden.add("diagnostics")
    for path in (ROOT / folder).rglob("*.py"):
        assert forbidden.isdisjoint(_dependencies(path)), path


def test_cli_uses_the_pipeline_and_does_not_run_individual_passes():
    dependencies = set(_dependencies(ROOT / "cli.py"))
    assert "pipeline" in dependencies
    assert not dependencies.intersection({"resolve", "resolution", "check", "run_checks"})


@pytest.mark.parametrize("name", ["arch", "check", "finding", "resolve"])
def test_retired_top_level_modules_stay_removed(name):
    assert not (ROOT / f"{name}.py").exists()
