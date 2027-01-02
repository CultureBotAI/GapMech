"""Exercise the reader-facing documentation against the real schema and theme."""
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from mkdocs.commands.build import build
from mkdocs.config import load_config

from gapmech import docs


def build_fixture(tmp_path, schema_text=None):
    source = tmp_path / "docs"
    source.mkdir()
    (source / "index.md").write_text("# Gap explorer\n")
    if schema_text:
        (source / "elements").mkdir()
        (source / "elements/index.md").write_text(schema_text)
    cfg = load_config(config_file=str(docs.REPO_ROOT / "mkdocs.yml"),
                      docs_dir=str(source), site_dir=str(tmp_path / "site"),
                      nav=[{"Gap explorer": "index.md"}])
    build(cfg)
    return tmp_path / "site"


def test_schema_identifiers_remain_readable_without_dead_navigation(tmp_path):
    namespace = "https://w3id.org/CultureBotAI/gapmech"
    term = namespace + "/slot/readouts"
    linkml = "https://w3id.org/linkml/String"
    text = f"# Schema\n\nURI: [gapmech:slot/readouts]({term})\n\n* from schema: {namespace}\n\n[LinkML]({linkml})"
    site = build_fixture(tmp_path, text)
    page = BeautifulSoup((site / "elements/index.html").read_text(), "html.parser").article
    assert {tag["href"] for tag in page.select("a[href]") if tag["href"].startswith("https://w3id.org/")} == {linkml}
    assert term in page.get_text() and namespace in page.get_text()


def test_missing_address_offers_a_visible_route_to_the_explorer(tmp_path):
    site = build_fixture(tmp_path)
    body = BeautifulSoup((site / "404.html").read_text(), "html.parser")
    link = body.select_one("article a[href]")
    assert link and link.get_text(strip=True) == "Open the gap explorer"
    assert urljoin("https://culturebotai.github.io/GapMech/lost/nested/", link["href"]) == (
        "https://culturebotai.github.io/GapMech/"
    )
