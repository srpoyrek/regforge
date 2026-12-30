"""Publish the tested DemoMCU reference and its SVD beside the HTML target page."""

from pathlib import Path
from urllib.parse import quote

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File, Files
from mkdocs.structure.nav import Navigation

TESTS = Path(__file__).resolve().parents[1] / "tests"


def on_files(files: Files, *, config: MkDocsConfig) -> None:
    """Use the same files as the HTML golden test so the preview stays in sync."""
    folder = "rules/targets/html" if config.use_directory_urls else "rules/targets"
    for source in (TESTS / "golden/html/minimal.html", TESTS / "fixtures/svd/minimal.svd"):
        files.append(File.generated(config, f"{folder}/{source.name}", abs_src_path=str(source)))


def on_nav(nav: Navigation, **kwargs: object) -> None:
    """Link the index files explicitly so a browser can follow the menu from disk."""
    for page in nav.pages:
        page.file.url = quote(page.file.dest_uri)
