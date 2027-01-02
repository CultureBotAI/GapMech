"""Exercise the reader-facing documentation against the real schema and theme."""
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from mkdocs.commands.build import build
from mkdocs.config import load_config

from gapmech import docs


def build_fixture(tmp_path):
    source = tmp_path / "docs"
    source.mkdir()
    (source / "index.md").write_text("# Gap explorer\n")
    cfg = load_config(config_file=str(docs.REPO_ROOT / "mkdocs.yml"),
                      docs_dir=str(source), site_dir=str(tmp_path / "site"),
                      nav=[{"Gap explorer": "index.md"}])
    build(cfg)
    return tmp_path / "site"


def test_missing_address_offers_a_visible_route_to_the_explorer(tmp_path):
    site = build_fixture(tmp_path)
    body = BeautifulSoup((site / "404.html").read_text(), "html.parser")
    link = body.select_one("article a[href]")
    assert link and link.get_text(strip=True) == "Open the gap explorer"
    assert urljoin("https://culturebotai.github.io/GapMech/lost/nested/", link["href"]) == (
        "https://culturebotai.github.io/GapMech/"
    )
