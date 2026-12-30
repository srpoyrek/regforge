"""Check that the published preview uses the tested reference and links to real registers."""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_html_target_preview(tmp_path):
    subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--strict", "--site-dir", str(tmp_path)],
        cwd=ROOT,
        check=True,
    )
    home = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert 'href="rules/targets/html/index.html"' in home
    folder = tmp_path / "rules/targets/html"
    page = (folder / "index.html").read_text(encoding="utf-8")
    assert 'href="../../../index.html"' in page
    assert 'href="../../device/peripheral/arrays/index.html#copies-and-views"' in page
    reference = folder / "minimal.html"
    assert reference.read_bytes() == (ROOT / "tests/golden/html/minimal.html").read_bytes()
    svd = ROOT / "tests/fixtures/svd/minimal.svd"
    assert (folder / "minimal.svd").read_bytes() == svd.read_bytes()

    assert "<iframe" in page and 'src="minimal.html#GPIOA"' in page
    assert 'href="minimal.html"' in page and 'href="minimal.svd"' in page
    anchors = re.findall(r'(?:href|src)="minimal\.html#([^"]+)"', page)
    output = reference.read_text(encoding="utf-8")
    assert "GPIOA.MODER" in anchors
    for anchor in anchors:
        assert f'id="{anchor}"' in output

    for path in (tmp_path / "rules").rglob("index.html"):
        article = path.read_text(encoding="utf-8").split("<article", 1)[1].split("</article>", 1)[0]
        for marker in (
            "Code:",
            "Tests:",
            "svdsurvey",
            "hardware-map.md",
            "TODO.md",
            "In your files",
            "Not here yet",
        ):
            assert marker not in article, (path, marker)
    for target in ("formats/svd", "targets/c"):
        examples = (tmp_path / "rules" / target / "index.html").read_text(encoding="utf-8")
        assert examples.count("<details>") == 8
        assert "<details markdown=" not in examples
