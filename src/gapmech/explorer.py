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
    with ZipFile(source / "data.zip") as bundle:
        if sorted(bundle.namelist()) != sorted(expected):
            raise ValueError("Explorer archive does not match the manifest")
        for name, digest in expected.items():
            (assets / name).write_bytes(verify(bundle.read(name), digest, name))
    for name in (*RUNTIME, "manifest.json"):
        (assets / name).write_bytes(files["assets/gaps/" + name])

    env = Environment(loader=FileSystemLoader(PACKAGE_DIR / "templates"),
                      autoescape=True, undefined=StrictUndefined)
    settings = site.load()
    dates = sorted({datetime.fromisoformat(row["acquired_at"]).date() for row in manifest["sources"]})
    html = env.get_template("explorer.html").render(
        browser=browser_html(files), revision=pin["revision"], records=records,
        date=" – ".join(day.isoformat() for day in sorted({dates[0], dates[-1]})),
        items=f'{manifest["counts"]["items"]:,}', sources=len(manifest["sources"]),
        theme=settings["theme"], **site.colors(settings),
    )
    (docs / "index.html").write_text(html, encoding="utf-8")
