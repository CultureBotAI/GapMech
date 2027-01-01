"""Read one consistent local harvest, preserving the native discussion and review boundaries."""

import hashlib
import json
import re
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from .gap_policy import disposition

PACIFIC = ZoneInfo("America/Los_Angeles")
HEX = re.compile("[a-f0-9]{64}")
MECH = re.compile("[A-Za-z0-9]+Mech")
FRESH = {"complete", "partial"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def native_open(row):
    return bool(row and row["kind"] in {"KNOWLEDGE_GAP", "OPEN_QUESTION"}
                and row["status"] in {"OPEN", "UNDER_DISCUSSION"})


def active(row):
    return native_open(row) and disposition(row) == "lead"


def local_date(timestamp):
    dt = datetime.fromisoformat(timestamp)
    require(dt.tzinfo is not None, "Expected time zone")
    return dt.astimezone(PACIFIC).date()


def coverage(run):
    return {s["mech"]: s["coverage"] for s in run["sources"]}


def movements(db, runs, rows, days):
    """Rewind native rows to the closing run on the requested Pacific calendar day."""
    now = runs[-1]
    target = local_date(now["checked_at"]) - timedelta(days=days)
    baseline = next((r for r in reversed(runs) if local_date(r["checked_at"]) == target), None)
    if not baseline:
        return {"unavailable": "No comparable baseline on " + target.isoformat()}
    affected = set()
    events = dict(new=0, opened_or_reclassified=0, resolved=0, removed=0, other_exits=0)
    old = rows.copy()
    for run in reversed(runs):
        if (run["outcome"] != "success" or run["policy"] != now["policy"]
                or coverage(run) != coverage(now)):
            return {"unavailable": "Coverage, policy or run outcome changed"}
        if run == baseline:
            break
        totals = Counter()
        for key, change, before, after in db.execute(
            "SELECT key, change, before_row, after_row FROM changes WHERE run_id=?", (run["id"],)
        ):
            a = json.loads(before) if before else None
            b = json.loads(after) if after else None
            require(old.get(key) == b and (a or b) and all(
                row["discussion_key"] == key for row in (a, b) if row
            ), "Invalid transition")
            require(change == ("added" if not a else "removed" if not b else "changed"),
                    "Mislabeled transition")
            if active(b) and not active(a):
                events["opened_or_reclassified" if a else "new"] += 1
            if active(a) and not active(b):
                exit_kind = "resolved" if b and b["status"] == "RESOLVED" else "other_exits"
                events[exit_kind if b else "removed"] += 1
            if a:
                old[key] = a
            else:
                del old[key]
            if not (active(a) and active(b)):
                affected.add(key)
            totals[change] += 1
        require(totals == Counter(run["changes"]), "Incomplete change history")
    require(len(old) == baseline["verified_items"], "Baseline size mismatch")
    start = {k for k, v in old.items() if active(v)}
    end = {k for k, v in rows.items() if active(v)}
    return {
        "baseline": baseline["id"],
        **events,
        "persistent": len((start & end) - affected),
    }


def read_harvest(path, screen=None):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        runs = [
            dict(json.loads(body), id=i, checked_at=checked, outcome=outcome, policy=policy)
            for i, checked, outcome, body, policy in db.execute(
                "SELECT id, checked_at, outcome, summary, policy FROM runs "
                "LEFT JOIN run_policies ON id=run_id WHERE stage='fleet' ORDER BY id"
            )
        ]
        require(runs and runs[-1]["outcome"] in {"success", "partial"}, "Latest fleet run failed")
        run = runs[-1]
        latest = db.execute("SELECT id, stage, outcome FROM runs ORDER BY id DESC LIMIT 1").fetchone()
        require(run["policy"] and len(coverage(run)) == len(run["sources"]), "Invalid source list")
        rows, pins, counts = {}, {}, {}
        for src in run["sources"]:
            name = src["mech"]
            require(MECH.fullmatch(name), "Invalid source name")
            require(src["coverage"] in FRESH | {"unavailable", "held", "unsupported"}, "Unexpected coverage")
            if src["coverage"] not in FRESH:
                continue
            saved = db.execute(
                "SELECT revision, rows FROM sources WHERE mech=? AND policy=?", (name, run["policy"])
            ).fetchone()
            require(saved and saved[0] == src["revision"], "Source revision or policy mismatch")
            pins[name] = saved[0]
            items = json.loads(saved[1])
            require(len(items) == src["items"], "Source count mismatch")
            counts[name] = sum(map(active, items))
            for item in items:
                key = item["discussion_key"]
                require(HEX.fullmatch(key) and HEX.fullmatch(item["record_key"]) and key not in rows
                        and item["mech"] == name, "Unexpected or duplicate discussion")
                rows[key] = item
        require(len(rows) == run["verified_items"], "Fleet count mismatch")
        windows = {label: movements(db, runs, rows, days) for label, days in (("day", 1), ("week", 7))}
    native = [r for r in rows.values() if native_open(r)]
    buckets = Counter(map(disposition, native))
    opened = [r for r in native if active(r)]
    leads = None
    if screen:
        check = json.loads(screen.read_bytes())
        require(sha(screen.read_bytes())[:12] == screen.stem.split("-")[-1], "Screen digest mismatch")
        if (check["policy"] == run["policy"] and check["run"]["sources"] == run["sources"]
                and check["queries"] == len(native)):
            pairs = check["pairs"]
            for pair in pairs:
                a, b = pair["left"], pair["right"]
                require(a["mech"] != b["mech"] and native_open(a)
                        and all(rows.get(r["discussion_key"]) == r for r in (a, b))
                        and ((pair["relationship"] == "open-resolved" and b["status"] == "RESOLVED")
                             or (pair["relationship"] == "open-open" and native_open(b))), "Invalid lead")
            leads = {"run": check["run"]["run_id"], "pairs": [
                pair for pair in pairs if all(disposition(pair[k]) == "lead" for k in ("left", "right"))
            ]}
    return {
        "checked": run["checked_at"], "run": run["id"], "policy": run["policy"], "last_attempt": latest,
        "outcome": run["outcome"], "coverage": coverage(run), "pins": pins, "discussion_count": len(rows),
        "retained_excluded": run["retained_items"], "active": len(opened), "by_source": counts,
        "native_count": len(native), "maintenance": buckets["maintenance"],
        "candidates": buckets["candidate"],
        "by_kind": Counter(r["kind"] for r in opened), "by_lane": Counter(r["lane"] for r in opened),
        "records": len({r["record_key"] for r in opened}), "changes": windows, "leads": leads,
    }, opened
