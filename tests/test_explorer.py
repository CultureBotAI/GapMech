"""The GapMech homepage uses a checked, self-contained discussion snapshot."""

import csv
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from gapmech import explorer
from gapmech.gap_policy import load_routes


def test_disagreement_review():
    with Path("curation/disagreement-review-2027-01-01.tsv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert len(rows) == len({r["discussion"] for r in rows}) == 56
    assert all(r["reason"].strip() and r["action"] in {"owner", "split", "context", "correction"}
               for r in rows)
    routed = {r["discussion_id"] for r in load_routes().values()
              if r["issue"].endswith(("/NaturalProductMech/issues/1304", "/TraitMech/issues/2216"))}
    assert {r["discussion"] for r in rows if r["action"] == "owner"} == routed
    assert len(routed) == 12


def test_build(tmp_path):
    explorer.build(tmp_path, records=7)
    home = (tmp_path / "index.html").read_text()
    assert "Curated records (7)" in home
    assert 'href="claims-and-gaps/"' in home
    assert home.index('href="#content"') < home.index("<nav")
    assert '<main id="content" tabindex="-1">' in home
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
    routes = load_routes()
    for name, digest in explorer.shards(manifest).items():
        explorer.verify((assets / name).read_bytes(), digest, name)
    routed = {r["id"]: r for r in index["items"] if r["id"] in routes}
    assert len(routed) == len(routes) == 203
    with Path("curation/curation-review-2027-01-01.tsv").open(encoding="utf-8") as stream:
        reviewed = list(csv.DictReader(stream, delimiter="\t"))
    archived = {r["id"] for r in reviewed if r["coverage"] == "archive"}
    assert len(archived) == 345
    assert {r["id"] for r in reviewed} & {r["id"] for r in index["items"]} == archived
    assert archived & routed.keys() == {r["id"] for r in reviewed
                                        if r["coverage"] == "archive" and r["action"] == "owner"}
    assert sum(r["issue_url"].endswith("/NaturalProductMech/issues/1304") for r in routed.values()) == 2
    assert sum(r["issue_url"].endswith("/TraitMech/issues/2216") for r in routed.values()) == 10
    example = next(iter(routed.values()))
    rewritten = dict(example, kind="KNOWLEDGE_GAP", prompt="Does the effect persist in a different context?")
    with pytest.raises(ValueError, match="stale"):
        explorer.publish_shard(assets, {}, json.dumps({"items": [rewritten]}).encode(), routes, set())
    assert all(r["kind"] == "CURATION_TODO" and r["issue_url"] == routes[uid]["issue"]
               for uid, r in routed.items())
    assert {r["discussion_id"] for r in routed.values() if r["issue_url"].endswith("/3175")} == {
        "guided_by_mreb", "guides_the_elongasome", "flagellum_homology"
    }
    if shutil.which("node"):
        subprocess.run(["node", "--check", assets / "browser.js"], check=True)
        subprocess.run(["node", Path(__file__).with_name("gap_scope.cjs"), assets], check=True)
    assert (assets / "browser.js").read_text().count("link('Owner issue', item.issue_url)") == 2
    assert len(terms["terms"]) > 0 and terms["summary"]["accepted_occurrences"] > 0
    assert (assets / "search-worker.js").read_bytes() == (
        explorer.SOURCE / "assets/gaps/search-worker.js"
    ).read_bytes()


def test_fail_closed_on_bad_path_or_checksum():
    with pytest.raises(ValueError, match="controls"):
        explorer.project_runtime("browser.js", b"changed controls")
    manifest = json.loads((explorer.SOURCE / "assets/gaps/manifest.json").read_bytes())
    manifest["embedding"]["url"] = str(Path("..") / "untrusted.json")
    with pytest.raises(ValueError, match="Invalid or duplicate"):
        explorer.shards(manifest)
    with pytest.raises(ValueError, match="checksum mismatch"):
        explorer.verify(b"altered", manifest["terms"]["sha256"], "terms")
