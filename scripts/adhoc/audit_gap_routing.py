"""2027-01-01 GapMech research review. Compare a local gap-harvest gaps export
with the pinned public explorer. Report coverage and unresolved key counts.
With --traits, inspect public native discussion identifiers for unmatched keys.
With --repos, compare routed prompts at the daily pins. With --ledger,
recount the December public report only if all native rows were unchanged.
Keep the resulting audit in the ignored work area. Run with PYTHONPATH=src.
"""

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import tarfile
from collections import Counter
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

import yaml

from gapmech.gap_policy import discussion_key, load_harvest_routes, project, prompt_digest
from gapmech.native_summary import native_open, read_harvest
from gapmech.trait_summary import traits


def digest(parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def compare_prompts(export, public, repos):
    pins = {s["mech"]: s.get("revision") for s in export["latest_fleet"]["sources"]}
    routes = load_harvest_routes()
    daily = {discussion_key(uid): row for uid, row in routes.items() if "source_path" in row}
    checked = Counter()
    changed = []
    for row in export["rows"]:
        source = public.get(row["discussion_key"]) or daily.get(row["discussion_key"])
        if not source or source["id"] not in routes:
            continue
        owner = source["mech"]
        path = source.get("source_path") or source["source_url"].split("/", 7)[7]
        pin = pins[owner]
        if not pin or len(pin) != 40 or not all(c in "0123456789abcdef" for c in pin):
            raise ValueError("Invalid source pin")
        raw = subprocess.check_output(["git", "-C", repos / owner, "show", pin + ":" + path],
                                      env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL=""))
        record = yaml.load(raw, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        item, = (d for d in record["discussions"] if d["discussion_id"] == source["discussion_id"])
        if "source_path" in source and (record["identifier"] != source["record_id"]
                                        or row["mech"] != owner or item["kind"] != row["kind"]
                                        or item["status"] != row["status"]):
            raise ValueError("Review daily-only discussion identity or state")
        if prompt_digest(item["prompt"]) != routes[source["id"]]["prompt_sha256"]:
            changed.append((owner, source["discussion_id"]))
        checked[owner] += 1
    print("Compared prompts", checked, "changed", changed)
    if changed or sum(checked.values()) != project(export)["maintenance"]:
        raise ValueError("Review current prompts")


def recount(ledger, export, repo):
    latest, opened = read_harvest(ledger)
    if opened != project(export)["rows"] and sorted(r["discussion_key"] for r in opened) != sorted(
        r["discussion_key"] for r in project(export)["rows"]
    ):
        raise ValueError("Summary and daily export differ")
    print("Latest", latest["run"], latest["outcome"], latest["active"], latest["records"],
          latest["by_source"])
    with closing(sqlite3.connect(ledger.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        runs = db.execute("SELECT id, policy, outcome, summary FROM runs JOIN run_policies ON id=run_id "
                          "WHERE stage='fleet' AND id>=21 "
                          "ORDER BY id").fetchall()
        if ([r[0] for r in runs] != list(range(21, latest["run"] + 1)) or latest["run"] not in (31, 32)
                or any(p != latest["policy"] or (i <= 30 and outcome != "success")
                       or sum(json.loads(body)["changes"].values()) for i, p, outcome, body in runs)
                or db.execute("SELECT count(*) FROM changes WHERE run_id>21").fetchone()[0]):
            raise ValueError("Recount requires the unchanged December ledger")
        historical = json.loads(runs[7][3])
        rows = {name: json.loads(blob) for name, blob in db.execute(
            "SELECT mech,rows FROM sources WHERE policy=?", (latest["policy"],)
        )}
        for source in historical["sources"]:
            if len(rows.get(source["mech"], [])) != source["items"]:
                raise ValueError("Different historical population")
        native = [r for items in rows.values() for r in items if native_open(r)]
        result = project(dict(rows=native, count=len(native), latest_fleet=historical))
        leads = result.pop("rows")
        result.pop("latest_fleet")
        print("December 28 projection", result, "records", len({r["record_key"] for r in leads}),
              Counter(r["mech"] for r in leads))
        if repo:
            pin = next(s["revision"] for s in historical["sources"] if s["mech"] == "TraitMech")
            print("Trait co-location", traits(repo, pin, leads)["co_located"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("--traits", type=Path)
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--repos", type=Path)
    args = parser.parse_args()
    root = Path("vendor/xmech")
    entry = json.loads((root / "assets/gaps/manifest.json").read_bytes())["index"]
    with ZipFile(root / "data.zip") as bundle:
        raw = bundle.read(entry["url"])
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError("Unexpected public index")
    public = {discussion_key(r["id"]): r for r in json.loads(raw)["items"]}
    export = json.loads(args.export.read_bytes())
    rows = export["rows"]
    if args.repos:
        compare_prompts(export, public, args.repos)
    if args.ledger:
        recount(args.ledger, export, args.traits)
    for name in sorted({r["mech"] for r in rows}):
        subset = [r for r in rows if r["mech"] == name]
        print(name, len(subset), "public matches", sum(r["discussion_key"] in public for r in subset))
    if not args.traits:
        return
    missing = {r["discussion_key"] for r in rows if r["mech"] == "TraitMech"} - public.keys()
    pin = next(r["revision"] for r in export["latest_fleet"]["sources"] if r["mech"] == "TraitMech")
    if len(pin) != 40 or not all(c in "0123456789abcdef" for c in pin):
        raise ValueError("Invalid source pin")
    with subprocess.Popen(["git", "-C", args.traits, "archive", pin, "data/traits"],
                          stdout=subprocess.PIPE) as git:
        with tarfile.open(fileobj=git.stdout, mode="r|") as archive:
            for file in archive:
                if not file.isfile() or not file.name.endswith(".yaml"):
                    continue
                raw = archive.extractfile(file).read()
                if b"KNOWLEDGE_GAP" not in raw and b"OPEN_QUESTION" not in raw:
                    continue
                record = yaml.load(raw, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
                for item in record.get("discussions", []):
                    parts = ["culturebotai/traitmech", file.name, record["identifier"], item["discussion_id"]]
                    k = discussion_key("gap-" + digest(parts))
                    if k in missing:
                        print(file.name, item["discussion_id"])
                        missing.remove(k)
        if git.wait() or missing:
            raise ValueError(f"Unmatched native identities: {len(missing)}")


if __name__ == "__main__":
    main()
