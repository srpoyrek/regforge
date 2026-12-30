"""Traversal modules and tests share the same structure."""

import ast
from pathlib import Path

import regforge.traversal as traversal


def test_each_traversal_module_has_tests_and_no_writer_dependencies():
    source = Path(traversal.__file__).parent
    for module in source.glob("*.py"):
        if module.stem != "__init__":
            assert Path(__file__).with_name(f"test_{module.stem}.py").is_file()
        for node in ast.walk(ast.parse(module.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                assert "writers" not in (node.module or "").split(".")
            if isinstance(node, ast.Import):
                assert all("writers" not in item.name.split(".") for item in node.names)
