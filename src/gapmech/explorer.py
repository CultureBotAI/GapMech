"""Publish a pinned X-Mech explorer, independent of the curated record store."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from . import site
from .gap_policy import load_harvest_routes, prompt_digest
from .paths import PACKAGE_DIR, REPO_ROOT

SOURCE = REPO_ROOT / "vendor" / "xmech"
HUB = "https://culturebotai.github.io"
RUNTIME = ("browser.css", "browser.js", "embedding-map.js", "search-core.js", "search-worker.js")
FILES = ("knowledge-gaps.md", "_includes/gaps-summary.html",
         *("assets/gaps/" + name for name in (*RUNTIME, "manifest.json")))


def shards(manifest: dict) -> dict[str, str]:
    """Only publish content-addressed JSON paths enumerated by the browser manifest."""
    descriptors = [manifest[key] for key in ("index", "terms", "analytics", "embedding")]
    descriptors.extend(manifest["details"].values())
    result = {}
    for entry in descriptors:
        name, digest = entry["url"], entry["sha256"]
        if (not re.fullmatch(r"[a-f0-9]{64}", digest)
                or not re.fullmatch(r"data/[A-Za-z0-9_-]+\." + digest[:16] + r"\.json", name)
                or name in result):
            raise ValueError(f"Invalid or duplicate explorer shard {name}")
        result[name] = digest
    return result


def verify(data: bytes, digest: str, name: str) -> bytes:
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Explorer checksum mismatch for {name}")
    return data


def browser_html(files: dict[str, bytes]) -> str:
    """Keep the upstream controls, IDs and script order. Resolve only known Jekyll tags."""
    page = files["knowledge-gaps.md"].decode()
    start = page.index('<div id="gap-browser"')
    body = page[start:page.index("## Bibliography", start)]
    for name in (*RUNTIME, "manifest.json"):
        body = body.replace("{{ '/assets/gaps/" + name + "' | relative_url }}", "explorer/" + name)
    body = body.replace('{% include gaps-summary.html %}', files["_includes/gaps-summary.html"].decode())
    body = body.replace('href="/mechs/"', f'href="{HUB}/mechs/"')
    body = body.replace('    <p><a href="{{ \'/mechs/\' | relative_url }}">All Mech projects</a></p>', "")
    body = body.replace("<h1>Knowledge gaps</h1>", "")
    body = body.replace("Discussion embedding map", "Text embedding map")
    if "{{" in body or "{%" in body or "<h1" in body:
        raise ValueError("Review the upstream explorer template before publishing")
    return body


def publish_shard(assets, entry, data, routes, seen=None):
    """Preserve source IDs and evidence, moving reviewed tasks to All discussions."""
    doc = json.loads(data)
    rows = doc["items"] if seen is not None else doc["proposed_experiments"]["items"]
    changed = False
    for row in rows.values() if isinstance(rows, dict) else rows:
        uid = row["id"]
        route = routes.get(uid)
        if not route:
            continue
        if (row["kind"] not in {"OPEN_QUESTION", "KNOWLEDGE_GAP"} or row["status"] != "OPEN"
                or any(row[k] != route[k] for k in ("mech", "record_id"))
                or prompt_digest(row["prompt"]) != route["prompt_sha256"]
                or seen is not None and (uid in seen or row["discussion_id"] != route["discussion_id"])):
            raise ValueError(f"Review stale or duplicate issue route for {uid}")
        row["kind"] = "CURATION_TODO"
        row["issue_url"] = route["issue"]
        if seen is not None:
            seen.add(uid)
        changed = True
    if changed:
        data = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
        digest = hashlib.sha256(data).hexdigest()
        entry["url"] = entry["url"].replace("." + entry["sha256"][:16] + ".", "." + digest[:16] + ".")
        entry["sha256"] = digest
    (assets / entry["url"]).write_bytes(data)


def project_runtime(name, data):
    """Adapt the verified pinned UI. Require review when the upstream controls change."""
    if name not in {"search-core.js", "browser.js"}:
        return data
    replacements = [(b"'KNOWLEDGE_GAP', 'HUMAN_MODEL_MISMATCH'",
                     b"'KNOWLEDGE_GAP', 'OPEN_QUESTION'", 1 if name == "search-core.js" else 2)]
    if name == "browser.js":
        replacements.append((b"KNOWLEDGE_GAP and HUMAN_MODEL_MISMATCH",
                             b"KNOWLEDGE_GAP and OPEN_QUESTION", 1))
        replacements.append((b"state.gap = id; if (update) historyState(false);",
                             b"if (state.gap === id) update = false;\n    "
                             b"state.gap = id; if (update) historyState(false);", 1))
        for marker, target in ((b"if (item.posed_date) meta.append", b"meta"),
                               (b"if (source.record_url) sourceLinks.append", b"sourceLinks")):
            link = (b"if (item.issue_url) " + target + b".append(document.createTextNode(' | '), "
                    b"link('Owner issue', item.issue_url));\n    ")
            replacements.append((marker, link + marker, 1))
    for old, new, count in replacements:
        if data.count(old) != count:
            raise ValueError(f"Review research question controls in {name}")
        data = data.replace(old, new)
    return data


def build(docs: Path, records: int, source: Path = SOURCE) -> None:
    """Build under the project prefix, without GitHub or an embedding service."""
    pin = json.loads((source / "pin.json").read_bytes())
    files = {name: verify((source / name).read_bytes(), pin["sha256"][name], name) for name in FILES}
    manifest = json.loads(files["assets/gaps/manifest.json"])
    expected = shards(manifest)
    assets = docs / "explorer"
    if assets.exists():
        shutil.rmtree(assets)
    (assets / "data").mkdir(parents=True)
    routes = load_harvest_routes()
    archived = {uid for uid, route in routes.items() if "source_path" not in route}
    indexed, detailed = set(), set()
    with ZipFile(source / "data.zip") as bundle:
        if sorted(bundle.namelist()) != sorted(expected):
            raise ValueError("Explorer archive does not match the manifest")
        for key in ("terms", "embedding"):
            name = manifest[key]["url"]
            (assets / name).write_bytes(verify(bundle.read(name), expected[name], name))
        for entry, seen in [(manifest["index"], indexed), (manifest["analytics"], None),
                            *((entry, detailed) for entry in manifest["details"].values())]:
            name = entry["url"]
            publish_shard(assets, entry, verify(bundle.read(name), expected[name], name), routes, seen)
    if indexed != archived or detailed != indexed:
        raise ValueError("Reconcile issue routes against the pinned search and detail shards")
    (assets / "manifest.json").write_text(json.dumps(manifest, sort_keys=True), encoding="utf-8")
    for name in RUNTIME:
        (assets / name).write_bytes(project_runtime(name, files["assets/gaps/" + name]))

    env = Environment(loader=FileSystemLoader(PACKAGE_DIR / "templates"),
                      autoescape=True, undefined=StrictUndefined)
    settings = site.load()
    dates = sorted({datetime.fromisoformat(row["acquired_at"]).date() for row in manifest["sources"]})
    html = env.get_template("explorer.html").render(
        browser=browser_html(files), revision=pin["revision"], records=records,
        date=" – ".join(day.isoformat() for day in sorted({dates[0], dates[-1]})),
        items=f'{manifest["counts"]["items"]:,}', sources=len(manifest["sources"]),
        routed=len(indexed), theme=settings["theme"], **site.colors(settings),
    )
    (docs / "index.html").write_text(html, encoding="utf-8")
