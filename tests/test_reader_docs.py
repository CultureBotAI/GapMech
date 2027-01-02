"""Exercise the reader-facing documentation against the real schema and theme."""
import re
from urllib.parse import urljoin
from zipfile import ZipFile

import pytest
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
    text = (f"# Schema\n\nURI: [gapmech:slot/readouts]({term})\n\n"
            f"* from schema: {namespace}\n\n[LinkML]({linkml})")
    site = build_fixture(tmp_path, text)
    page = BeautifulSoup((site / "elements/index.html").read_text(), "html.parser").article
    assert {tag["href"] for tag in page.select('a[href^="https://w3id.org/"]')} == {linkml}
    assert term in page.get_text() and namespace in page.get_text()


def test_date_or_datetime_links_to_its_linkml_reference(tmp_path):
    uri = "https://w3id.org/linkml/DateOrDatetime"
    site = build_fixture(tmp_path, f"# Type\n\n[linkml:DateOrDatetime]({uri})")
    link = BeautifulSoup((site / "elements/index.html").read_text(), "html.parser").find(
        "a", string="linkml:DateOrDatetime"
    )
    assert link["href"] == "https://linkml.io/linkml-model/latest/docs/DateOrDatetime/"


@pytest.fixture
def generated_docs(tmp_path, monkeypatch):
    monkeypatch.setattr(docs, "DOCS", tmp_path)
    monkeypatch.setattr(docs, "BUILD_DIR", tmp_path / "build")
    monkeypatch.setattr(docs.explorer, "build", lambda *_: None)
    docs.generate()
    return tmp_path


def test_type_headings_do_not_print_search_settings(generated_docs):
    types = generated_docs / "elements/types"
    assert (types / "DateOrDatetime.md").is_file()
    for page in types.glob("*.md"):
        assert "\n---\n\n# Type: " in page.read_text(), page.name


def test_downloads_link_to_each_export_and_include_the_original_records(generated_docs):
    links = set(re.findall(r"\]\(exports/([^)]*)\)", (generated_docs / "downloads.md").read_text()))
    expected = {row["file"] for row in docs.export.downloads(docs.export.settings())}
    assert links == expected
    assert all((generated_docs / "exports" / name).stat().st_size for name in links)
    with ZipFile(generated_docs / "exports/gapmech-records.zip") as archive:
        assert {p.rsplit("/", 1)[-1]: archive.read(p) for p in archive.namelist()} == {
            p.name: p.read_bytes() for p in docs.export.iter_records()
        }


def test_download_links_are_named_by_format(tmp_path, monkeypatch):
    monkeypatch.setattr(docs, "DOCS", tmp_path)
    page = docs.downloads_page()
    for row in docs.export.downloads(docs.export.settings()):
        assert f"[{row['label']}](exports/{row['file']})" in page


def test_missing_address_offers_a_visible_route_to_the_explorer(tmp_path):
    site = build_fixture(tmp_path)
    body = BeautifulSoup((site / "404.html").read_text(), "html.parser")
    link = body.select_one("article a[href]")
    assert link and link.get_text(strip=True) == "Open the gap explorer"
    assert urljoin("https://culturebotai.github.io/GapMech/lost/nested/", link["href"]) == (
        "https://culturebotai.github.io/GapMech/"
    )
