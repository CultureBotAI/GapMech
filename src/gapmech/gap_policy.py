"""Reviewed dispositions for the public explorer and the local harvest projections."""

import csv
import hashlib
import json
import re
import sys
from functools import cache

from .paths import REPO_ROOT

REGISTER = REPO_ROOT / "curation/issue_routes.tsv"
DAILY_REGISTER = REPO_ROOT / "curation/daily_issue_routes.tsv"
REASONS = {"identity", "representation", "sources", "attribution", "guidance"}
HEADER = ("mech", "record_id", "discussion_id", "id", "reason", "issue", "prompt_sha256")


def prompt_digest(prompt):
    """Ignore formatting-only whitespace changes to a reviewed question."""
    return hashlib.sha256(" ".join(prompt.split()).encode()).hexdigest()


def load_routes(path=REGISTER, *, daily_only=False):
    """Only accept exact public identities and links in the owning repository."""
    routes = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        expected = [*HEADER, "source_path"] if daily_only else list(HEADER)
        if reader.fieldnames != expected:
            raise ValueError("Invalid issue register header")
        for row in reader:
            owner = row["mech"]
            prefix = f"https://github.com/CultureBotAI/{owner}/issues/"
            if (None in row or not all(row.values()) or row["id"] in routes
                    or not re.fullmatch(r"[A-Za-z0-9]+Mech", owner)
                    or not re.fullmatch("gap-[a-f0-9]{64}", row["id"])
                    or not re.fullmatch("[a-f0-9]{64}", row["prompt_sha256"])
                    or row["reason"] not in REASONS
                    or not re.fullmatch(re.escape(prefix) + "[1-9][0-9]*", row["issue"], re.ASCII | re.I)):
                raise ValueError(f"Invalid or duplicate issue route at line {reader.line_num}")
            if daily_only:
                source = row["source_path"]
                parts = ["culturebotai/" + owner.lower(), source, row["record_id"], row["discussion_id"]]
                raw = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()
                if (owner != "TraitMech"
                        or not re.fullmatch(r"data/traits/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.yaml", source)
                        or row["id"] != "gap-" + hashlib.sha256(raw).hexdigest()):
                    raise ValueError("Invalid daily source identity")
            routes[row["id"]] = row
    if not routes and not daily_only:
        raise ValueError("Empty issue register")
    return routes


def load_harvest_routes(archive=REGISTER, daily=DAILY_REGISTER):
    """Include reviewed native discussions newer than the frozen explorer."""
    routes = load_routes(archive)
    extra = load_routes(daily, daily_only=True)
    identities = {(r["mech"], r["record_id"], r["discussion_id"]) for r in routes.values()}
    for uid, row in extra.items():
        identity = row["mech"], row["record_id"], row["discussion_id"]
        if uid in routes or identity in identities:
            raise ValueError("Duplicate daily issue route")
        identities.add(identity)
        routes[uid] = row
    return routes


def discussion_key(public_id):
    data = json.dumps(["GapMech.discussion.v1", public_id], separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


@cache
def routed_keys():
    """Map each discussion to its expected record key where the path is registered."""
    keys = {}
    for uid, route in load_harvest_routes().items():
        expected = None
        if "source_path" in route:
            parts = ["GapMech.record.v1", route["mech"], route["source_path"]]
            raw = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()
            expected = hashlib.sha256(raw).hexdigest()
        keys[route["mech"], discussion_key(uid)] = expected
    return keys


def disposition(row):
    """Source labels are leads. The harvest carries identities only, never question text."""
    key = row["mech"], row["discussion_key"]
    routes = routed_keys()
    if key in routes:
        if routes[key] is not None and routes[key] != row.get("record_key"):
            raise ValueError("Unexpected daily record key for a routed discussion")
        return "maintenance"
    if row["lane"] == "candidate":
        return "candidate"
    return "lead"


def project(export):
    """Filter only the gap list. Preserve fleet and source counters for audit."""
    if not isinstance(export, dict) or set(export) != {"rows", "count", "latest_fleet"}:
        raise ValueError("Expected the raw native gap list. Do not filter a projection again.")
    rows = export["rows"]
    if not isinstance(rows, list) or export["count"] != len(rows):
        raise ValueError("Invalid native discussion count")
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or row.get("kind") not in ("KNOWLEDGE_GAP", "OPEN_QUESTION")
                or row.get("status") not in ("OPEN", "UNDER_DISCUSSION")
                or row.get("lane") not in ("recorded", "candidate")
                or not re.fullmatch("[a-f0-9]{64}", str(row.get("discussion_key")))
                or row["discussion_key"] in seen or not row.get("mech")):
            raise ValueError("Unexpected or duplicate native discussion")
        seen.add(row["discussion_key"])
    leads = [r for r in rows if disposition(r) == "lead"]
    return dict(export, rows=leads, count=len(leads), native_count=len(rows),
                maintenance=sum(disposition(r) == "maintenance" for r in rows),
                candidates=sum(disposition(r) == "candidate" for r in rows))


if __name__ == "__main__":
    print(json.dumps(project(json.load(sys.stdin)), indent=2))
