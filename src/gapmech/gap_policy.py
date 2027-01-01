"""Reviewed dispositions for the public explorer and the local harvest projections."""

import csv
import hashlib
import json
import re
import sys
from functools import cache

from .paths import REPO_ROOT

REGISTER = REPO_ROOT / "curation/issue_routes.tsv"
REASONS = {"identity", "representation", "sources", "attribution", "guidance"}


def load_routes(path=REGISTER):
    """Only accept exact public identities and links in the owning repository."""
    routes = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != ["mech", "record_id", "discussion_id", "id", "reason", "issue"]:
            raise ValueError("Invalid issue register header")
        for row in reader:
            owner = row["mech"]
            prefix = f"https://github.com/CultureBotAI/{owner}/issues/"
            if (None in row or not all(row.values()) or row["id"] in routes
                    or not re.fullmatch(r"[A-Za-z0-9]+Mech", owner)
                    or not re.fullmatch("gap-[a-f0-9]{64}", row["id"])
                    or row["reason"] not in REASONS
                    or not re.fullmatch(re.escape(prefix) + "[1-9][0-9]*", row["issue"], re.ASCII | re.I)):
                raise ValueError(f"Invalid or duplicate issue route at line {reader.line_num}")
            routes[row["id"]] = row
    if not routes:
        raise ValueError("Empty issue register")
    return routes


def discussion_key(public_id):
    data = json.dumps(["GapMech.discussion.v1", public_id], separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


@cache
def routed_keys():
    return {(row["mech"], discussion_key(uid)) for uid, row in load_routes().items()}


def disposition(row):
    """Source labels are leads. The harvest carries identities only, never question text."""
    if (row["mech"], row["discussion_key"]) in routed_keys():
        return "maintenance"
    if row["lane"] == "candidate":
        return "candidate"
    return "lead"


def project(export):
    """Filter only the gap list. Preserve fleet and source counters for audit."""
    rows = export["rows"]
    if export["count"] != len(rows):
        raise ValueError("Invalid native discussion count")
    leads = [r for r in rows if disposition(r) == "lead"]
    return dict(export, rows=leads, count=len(leads), native_count=len(rows),
                maintenance=sum(disposition(r) == "maintenance" for r in rows),
                candidates=sum(disposition(r) == "candidate" for r in rows))


if __name__ == "__main__":
    print(json.dumps(project(json.load(sys.stdin)), indent=2))
