"""2027-01-01 GapMech follow-up on 348 flags. Check the archived private
screen and queue against the public snapshot and fetched Mech heads.
Only --inspect prints source text. Keep those notes outside version control.
Supply --receipts to check owner tickets, then --out for fresh TSVs.
Try --only 110 for a single real discussion before a full export.
Run with PYTHONPATH=src in the project environment.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from triage_research_leads import CHECKS, REVIEWED, digest, git, review_action

from gapmech.gap_policy import HEADER, prompt_digest

# Editorial decisions refer only to the hash-pinned, ordered 348-row subset.
# The ordinal counts discussions, including siblings on the same record.
CHECKLISTS = {1305: "historical-identity", 2218: "term-mappings", 2219: "trait-docs"}
HANDOFFS = {
    9: ("attribution", 1509),
    **dict.fromkeys((110, 111, 112), ("identity", 1305)),
    **dict.fromkeys((150, 226, 227, 228, 229), ("representation", 2218)),
    **dict.fromkeys((346, 347), ("identity", 2218)),
    **dict.fromkeys((274, 284, 285, 307, 308, 309, 314, 317, 318, 330, 334, 338, 340, 342, 344),
                    ("sources", 2219)),
}


def decision(number):
    if number in HANDOFFS:
        return "owner", *HANDOFFS[number]
    if number == 108:
        return "split", "composition", 3032
    if number in (1, 2):
        return "retain", "scope" if number == 1 else "membership", None
    if number in (13, 35, 53, 59, 67, 70, 74, 88, 92, 100, 102):
        return "split", "reporting", None
    if number <= 109:
        return "retain", "interpretation", None
    if number <= 260 or number == 348:
        return "split", "annotation", None
    if number in (337, 339, 341, 343, 345):
        return "retain", "mechanism", None
    return "split", "evidence", None


def ticket(row, number, receipts):
    if not number:
        return "-"
    url = f"https://github.com/CultureBotAI/{row['owner']}/issues/{number}"
    if not receipts:
        return url
    if number in CHECKLISTS:
        tag = CHECKLISTS[number]
        link = (receipts / f"{tag}.url").read_text().strip()
        body = (receipts / f"{tag}.md").read_text()
        target = f"- [ ] `{row['record']}` · `{row['discussion']}`"
    else:
        issue = json.loads((receipts / f"{number}.json").read_text())
        link, body = issue["url"], issue["body"]
        target = row["path"] if number == 1509 else row["discussion"]
    if url != link or target not in body:
        raise ValueError(f"Check owner ticket {number}")
    return url


def export(rows, args):
    decisions, archived, daily = [], [], []
    for i, r in enumerate(rows, 1):
        if args.only and i != args.only:
            continue
        action, reason, number = decision(i)
        issue = ticket(r, number, args.receipts)
        key = r["owner"], r["record"], r["discussion"], r["uid"]
        coverage = "archive" if r["public"] else "daily"
        decisions.append((*key, coverage, action, reason, issue))
        if action == "owner":
            route = *key, reason, issue, prompt_digest(r["prompt"])
            if r["public"]:
                archived.append(route)
            else:
                daily.append((*route, r["path"]))
    print("Actions", Counter(r[5] for r in decisions), "archive routes", len(archived),
          "daily routes", len(daily))
    if not args.out:
        return
    if not args.receipts:
        raise ValueError("Check issue receipts before writing")
    args.out.mkdir(mode=0o700)
    for name, header, data in (
        ("curation-review-2027-01-01.tsv", (*HEADER[:4], "coverage", "action", "reason", "issue"), decisions),
        ("append.tsv", (), archived),
        ("daily_issue_routes.tsv", (*HEADER, "source_path"), daily),
    ):
        with (args.out / name).open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            if header:
                writer.writerow(header)
            writer.writerows(data)


def pinned(path, checksum):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError(f"Unexpected revision of {path.name}")
    return raw.decode()


def flagged(screen, queue, repos):
    rows = pinned(screen, "66ce523d03039f29266c5ac22391c4b88f2de4b0e8863a889dde359022ee7b34")
    order = pinned(queue, "73210c0500ac596aff9113e7db4680cc28102acdd27d11bb8f9a6fbc60ac1bd4")
    heads = {m: git(repos / m, "rev-parse", "origin/main").decode().strip() for m in REVIEWED}
    by_key = {}
    for line in rows.splitlines():
        r = json.loads(line)
        by_key[r["owner"], r["record"], r["discussion"]] = r
    root = Path("vendor/xmech")
    index = json.loads((root / "assets/gaps/manifest.json").read_bytes())["index"]
    with ZipFile(root / "data.zip") as archive:
        raw = archive.read(index["url"])
    if hashlib.sha256(raw).hexdigest() != index["sha256"]:
        raise ValueError("Snapshot mismatch")
    public = {row["id"]: row for row in json.loads(raw)["items"]}
    result = []
    for item in csv.DictReader(order.splitlines(), delimiter="\t"):
        if item["review"] != "Separate curation":
            continue
        mech, record, discussion = (item[k] for k in ("mech", "record", "discussion"))
        r = by_key.pop((mech, record, discussion))
        if (r["revision"] != REVIEWED[mech] or r["current"] != "same" or r["head"] != heads[mech]
                or review_action(r) != item["review"]):
            raise ValueError(f"Recheck {mech} before using an older decision")
        uid = "gap-" + digest("culturebotai/" + mech.lower(), r["path"], record, discussion)
        source = public.get(uid)
        if source and (source["mech"], source["record_id"], source["discussion_id"], source["prompt"],
                       source["status"], source["kind"]) != (
                mech, record, discussion, r["prompt"], r["status"], r["kind"]):
            raise ValueError(f"Changed wording or identity for {uid}")
        result.append(dict(r, uid=uid, public=bool(source)))
    if len(result) != 348:
        raise ValueError("Incomplete screen")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screen", type=Path)
    parser.add_argument("queue", type=Path)
    parser.add_argument("repos", type=Path)
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("--receipts", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--only", type=int, choices=range(1, 349), metavar="N")
    args = parser.parse_args()
    rows = flagged(args.screen, args.queue, args.repos)
    print("By Mech and public coverage", Counter((r["owner"], r["public"]) for r in rows))
    export(rows, args)
    if args.inspect:
        for i, row in enumerate(rows, 1):
            why = " ".join((row["rationale"] or "").split())
            hits = sorted(set(re.findall(CHECKS[1][1], why, re.I)))
            print(i, row["record"].split(":")[-1], "public" if row["public"] else "daily",
                  " ".join(row["prompt"].split()), ",".join(hits), why, row["discussion"], sep="\t")


if __name__ == "__main__":
    main()
