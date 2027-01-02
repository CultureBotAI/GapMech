"""2027-01-01 GapMech vision review. Read private January screen and queue,
check identities and show the passages behind disagreement flags locally.
With --decisions, reconcile the editorial register and print review totals.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from triage_research_leads import CHECKS, REVIEWED, review_action

from gapmech.gap_policy import HEADER, REGISTER, prompt_digest


def table(path):
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screen", type=Path)
    parser.add_argument("queue", type=Path)
    parser.add_argument("--decisions", type=Path)
    parser.add_argument("--passages", action="store_true")
    parser.add_argument("--questions", action="store_true")
    parser.add_argument("--context", action="store_true")
    parser.add_argument("--routes", type=Path, help="Write proposed additions to a new TSV")
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.screen.read_text().splitlines()]
    by_id = {(r["owner"], r["record"], r["discussion"]): r for r in rows}
    entries = table(args.queue)
    if len(rows) != len(by_id) or len(by_id) != len(entries) or len(entries) != 1055:
        raise ValueError("Expected the complete dated queue")
    keys = ("mech", "record", "discussion")
    root = Path("vendor/xmech")
    index = json.loads((root / "assets/gaps/manifest.json").read_text())["index"]
    with ZipFile(root / "data.zip") as archive:
        raw = archive.read(index["url"])
    if hashlib.sha256(raw).hexdigest() != index["sha256"]:
        raise ValueError("Unexpected public snapshot")
    public = json.loads(raw)["items"]
    published = {(row["mech"], row["record_id"], row["discussion_id"]): row for row in public}
    flagged = []
    for item in entries:
        key = tuple(item[k] for k in keys)
        entry = by_id.pop(key)
        if entry["revision"] != REVIEWED[key[0]] or entry["current"] != "same":
            raise ValueError("Different snapshot")
        if item["rank"]:
            continue
        if item["review"] != review_action(entry):
            raise ValueError("Screen changed")
        if item["review"] != CHECKS[0][0]:
            continue
        flagged.append(key)
        if published[key]["prompt"] != entry["prompt"] or published[key]["status"] != entry["status"]:
            raise ValueError("Recheck source wording and status")
        if args.context:
            source = published.get(key, {})
            same = source.get("prompt") == entry["prompt"]
            print(len(flagged), key[1], "same" if same else "check", " ".join(entry["rationale"].split()))
        if args.questions:
            print(len(flagged), key[1], " ".join(entry["prompt"].split()))
        if args.passages:
            text = " ".join((entry["prompt"] + " " + (entry["rationale"] or "")).split())
            excerpts = [text[max(0, m.start()-68):m.end()+88]
                        for m in re.finditer(CHECKS[0][1], text, flags=re.I)]
            print(len(flagged), key[1], " / ".join(excerpts))
    if len(flagged) != 56:
        raise ValueError("Unexpected number of leads")
    print("Flagged", Counter(key[0] for key in flagged))
    if args.decisions:
        review = table(args.decisions)
        if len({k[2] for k in flagged}) != len(flagged) or (
            [item["discussion"] for item in review] != [k[2] for k in flagged]
        ):
            raise ValueError("Review must match every flagged lead once, in queue order")
        if any(not row["reason"].strip() or not row["action"].strip() for row in review):
            raise ValueError("Missing editorial decision")
        print("Review", Counter(row["action"] for row in review))
        if args.routes:
            additions = []
            existing = {row["id"]: row for row in table(REGISTER)}
            owners = {"TraitMech": ("sources", 2216), "NaturalProductMech": ("identity", 1304)}
            for decision, key in zip(review, flagged, strict=True):
                if decision["action"] != "owner":
                    continue
                reason, number = owners[key[0]]
                if f"{key[0]} #{number}" not in decision["reason"]:
                    raise ValueError("Verify owner reference")
                url = f"https://github.com/CultureBotAI/{key[0]}/issues/{number}"
                source = published[key]
                row = (*key, source["id"], reason, url, prompt_digest(source["prompt"]))
                previous = existing.get(source["id"])
                if previous and previous != dict(zip(HEADER, row, strict=True)):
                    raise ValueError("Conflicting prior route")
                if not previous:
                    additions.append(row)
            with args.routes.open("x", encoding="utf-8", newline="") as stream:
                csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(additions)
            print("New routes", len(additions))
    elif args.routes:
        parser.error("Use --decisions with --routes")


if __name__ == "__main__":
    main()
