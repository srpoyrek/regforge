"""Shared naming follows the hardware tree without depending on resolution or writers."""

import ast
from pathlib import Path

from regforge import naming


def test_naming_modules_mirror_the_hardware_and_have_tests():
    root = Path(naming.__file__).parent
    mirror = Path(__file__).parent
    ir = root.parent / "ir"
    for module in root.rglob("*.py"):
        if module.name == "__init__.py":
            continue
        relative = module.relative_to(root)
        assert (mirror / relative.parent / f"test_{module.name}").is_file(), relative
        if relative.parent != Path(".") and module.stem != "family":
            assert (ir / relative).is_file(), relative
        tree = ast.parse(module.read_text(encoding="utf-8"))
        assert len([n for n in tree.body if isinstance(n, ast.ClassDef)]) == 1, relative
        _check_dependencies(tree, relative)


def _check_dependencies(tree: ast.Module, relative: Path) -> None:
    """Naming has no dependency on passes, checks, diagnostics or writers."""
    forbidden = {"resolve", "resolution", "check", "finding", "writers"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            assert forbidden.isdisjoint((node.module or "").split(".")), relative
            if node.module in (None, "regforge"):
                assert forbidden.isdisjoint(alias.name for alias in node.names), relative
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert forbidden.isdisjoint(alias.name.split(".")), relative
