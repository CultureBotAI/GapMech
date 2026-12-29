"""The GapMech homepage uses a checked, self-contained discussion snapshot."""

import json
from pathlib import Path

import pytest

from gapmech import explorer


def test_build(tmp_path):
    explorer.build(tmp_path, records=7)
    home = (tmp_path / "index.html").read_text()
    assert "Curated records (7)" in home
    assert 'href="claims-and-gaps/"' in home
    assert 'href="records/tree.html"' in home and 'href="guide/"' in home
    assert 'class="gap-static-coverage"' in home
    assert "data-worker=\"explorer/search-worker.js\"" in home
    for name in ("gap-form", "gap-map-title", "gap-terms-title", "gap-pairs-title", "gap-analyses-title"):
        assert home.count(f'id="{name}"') == 1
        assert f'href="#{name}"' in home
    assert "{{" not in home and "href=\"/" not in home
    assets = tmp_path / "explorer"
    for name in explorer.RUNTIME:
        assert (assets / name).stat().st_size > 0
    manifest = json.loads((assets / "manifest.json").read_bytes())
    assert f'{manifest["counts"]["items"]:,} discussion items' in home
    assert all(s["acquired_at"][:10] in home for s in (manifest["sources"][0], manifest["sources"][-1]))
    index, embedding, terms = (
        json.loads((assets / manifest[key]["url"]).read_bytes()) for key in ("index", "embedding", "terms")
    )
    assert len(index["items"]) == len(embedding["points"]) == manifest["counts"]["items"] > 0
    assert {row["id"] for row in embedding["points"]} == {row["id"] for row in index["items"]}
    assert embedding["terms_sha256"] == manifest["terms"]["sha256"]
    assert len(terms["terms"]) > 0 and terms["summary"]["accepted_occurrences"] > 0
    assert (assets / "search-worker.js").read_bytes() == (
        explorer.SOURCE / "assets/gaps/search-worker.js"
    ).read_bytes()


def test_fail_closed_on_bad_path_or_checksum():
    manifest = json.loads((explorer.SOURCE / "assets/gaps/manifest.json").read_bytes())
    manifest["embedding"]["url"] = str(Path("..") / "untrusted.json")
    with pytest.raises(ValueError, match="Invalid or duplicate"):
        explorer.shards(manifest)
    with pytest.raises(ValueError, match="checksum mismatch"):
        explorer.verify(b"altered", manifest["terms"]["sha256"], "terms")
