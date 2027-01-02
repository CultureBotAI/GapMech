"""2027-01-01 follow-up to GapMech #50. Verify the mixed discussions against
the pinned archive and local Mech commits. Write a dated review order as TSV.
Run from the GapMech root with python -m scripts.adhoc.prioritize_mixed.
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote, unquote
from zipfile import ZipFile

from scripts.adhoc.triage_research_leads import REVIEWED, digest, discussions, git

REVIEW = Path("curation/curation-review-2027-01-01.tsv")
HEADER = ("priority", "mech", "record", "discussion", "review_focus", "source")
NEWER = {"traitmech:000757": "data/traits/genomics/anti_gabija_system.yaml"}

# Editorial choices for the frozen January 1 register only. Each of the 221
# records has exactly one split discussion. The full discussion ID is checked
# below and carried into the output, including for records with other siblings.
FIRST = {
    "CommunityMech:000362": "Distinguish a carbon stock change from a change in fixation rate.",
    "CommunityMech:000040": "Compare absolute numbers and relative shares of early and late arrivals.",
    "traitmech:000628": "Separate direct assimilation from indirect recovery of prey carbon.",
    "CommunityMech:000406": "Evaluate the field evidence for iron separately from other metals.",
    "traitmech:000644": "Distinguish completed lipid breakdown from droplet uptake.",
    "CommunityMech:000222": "Look for evidence of exchange beyond spatial proximity.",
    "traitmech:000691": "Distinguish silica deposition from the shaping of a wall element.",
    "traitmech:000730": "Check how much the physical context explains apparent contraction differences.",
}
NEXT = {
    "CommunityMech:000112": "Separate sequential transformation from a benefit to the first participant.",
    "CommunityMech:000181": "Check the direction of transfer independently of overall mineralization.",
    "CommunityMech:000271": "Separate abundance from contribution to the measured transformation.",
    "CommunityMech:000288": "Distinguish donor feedback from the direction of electron transfer.",
    "CommunityMech:000299": "Separate a proposed exchange from its contribution to the pair's performance.",
    "CommunityMech:000343": "Distinguish a shared response from dependence between partners.",
    "CommunityMech:000389": "Check the contribution of fungi beyond the bacterial survey.",
    "CommunityMech:000442": "Separate final community membership from labels and sequence citations.",
    "traitmech:000689": "Keep historical descendants and current collection material distinct.",
    "traitmech:000690": "Distinguish controlled deposition from indirect precipitation in one setting.",
    "traitmech:000692": "Distinguish shape control from localization during seta formation.",
    "traitmech:000710": "Distinguish recovery in the same cell from a reset in descendants.",
}
EVIDENCE = {
    "Check which movement the source measured and which explanation it excludes.": (581, 702, 703, 729),
    "Separate evidence for a reproductive event from conclusions about its mechanism.": (624, 625),
    "Identify the measured stage of uptake or feeding and the claim that depends on it.":
        (626, 627, 631, 632, 633, 634, 635, 636, 696, 700, 701),
    "Separate evidence of localization from evidence of a transport route.": (629, 648, 649),
    "Separate changes in cargo abundance from evidence of completed turnover.":
        (638, 639, 640, 641, 642, 647),
    "Separate an observed structure from a claim about its formation or function.":
        (652, 653, 654, 655, 656, 657, 658, 659, 660, 665, 675, 676, 677, 678, 679, 680, 681, 718),
    "Distinguish the reported event from a proposed explanation for it.": (682, 683, 684, 685, 694),
    "Compare the reported physiological outcome only within its documented context.":
        (704, 705, 706, 707, 712),
    "Identify the measured endpoint and keep distinct outcomes separate.": (724, 725, 727),
}


def priority(row):
    record = row["record_id"]
    if record in FIRST:
        return str(list(FIRST).index(record) + 1), FIRST[record]
    if record in NEXT:
        return "next", NEXT[record]
    if row["reason"] == "annotation":
        if row["discussion_id"].endswith("-defensefinder-model-gap"):
            return "annotation", "Separate what the database model labels from what a source observed."
        return "annotation", "Set aside identifier and classification work. Find an independent observation."
    if row["reason"] != "evidence":
        raise ValueError("Unassigned discussion")
    focus, = (text for text, ids in EVIDENCE.items() if record in {f"traitmech:{i:06}" for i in ids})
    return "evidence", focus


def plan():
    raw = REVIEW.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "2babe3992335070609c7a05d8851d4519e02b4585197270f007cc66c7d450cdb":
        raise ValueError("Reassess the changed review before ranking")
    rows = [r for r in csv.DictReader(raw.decode().splitlines(), delimiter="\t") if r["action"] == "split"]
    if len(rows) != 221 or len({r["record_id"] for r in rows}) != 221:
        raise ValueError("Reconcile multiple split discussions per record")
    root = Path("vendor/xmech")
    index = json.loads((root / "assets/gaps/manifest.json").read_bytes())["index"]
    with ZipFile(root / "data.zip") as archive:
        raw = archive.read(index["url"])
    if hashlib.sha256(raw).hexdigest() != index["sha256"]:
        raise ValueError("Archive digest mismatch")
    public = {r["id"]: r for r in json.loads(raw)["items"]}
    order = [*map(str, range(1, 9)), "next", "evidence", "annotation"]
    queue = []
    for r in rows:
        owner, record, name = r["mech"], r["record_id"], r["discussion_id"]
        source = public.get(r["id"])
        if source is None and r["coverage"] == "daily":
            path = NEWER[record]
        else:
            path = unquote(source["source_url"].split("/", 7)[7])
        if r["id"] != "gap-" + digest("culturebotai/" + owner.lower(), path, record, name):
            raise ValueError("Discussion identity mismatch")
        rank, focus = priority(r)
        queue.append((rank, owner, record, name, focus, path))
    return sorted(queue, key=lambda r: (order.index(r[0]), r[2]))


def verify(queue, repos):
    heads = {m: git(repos / m, "rev-parse", "origin/main").decode().strip() for m in {r[1] for r in queue}}
    for rank, owner, record, name, focus, path in queue:
        repo, pin = repos / owner, REVIEWED[owner]
        raw = git(repo, "show", pin + ":" + path)
        now = git(repo, "show", heads[owner] + ":" + path)
        previous, = (d for _, d in discussions(repo, pin, path, raw) if d["discussion"] == name)
        current, = (d for _, d in discussions(repo, heads[owner], path, now) if d["discussion"] == name)
        if (previous["record"] != record or previous["status"] != "OPEN"
                or previous["kind"] not in ("KNOWLEDGE_GAP", "OPEN_QUESTION")
                or current != dict(previous, revision=heads[owner])):
            raise ValueError(f"Reassess {record} {name}")
        pattern = r"""\s*-?\s*discussion_id:\s*['"]?""" + re.escape(name) + r"""['"]?\s*"""
        line, = (i for i, s in enumerate(raw.decode().splitlines(), 1) if re.fullmatch(pattern, s))
        url = f"https://github.com/CultureBotAI/{owner}/blob/{pin}/{quote(path)}#L{line}"
        yield rank, owner, record, name, focus, url


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repos", type=Path)
    parser.add_argument("--only", help="One exact record ID from the frozen selection")
    parser.add_argument("--out", type=Path, help="New TSV path. Omit for a plan without native reads.")
    args = parser.parse_args()
    queue = plan()
    if args.only:
        queue = [r for r in queue if r[2] == args.only]
        if len(queue) != 1:
            parser.error("Expected one reviewed discussion")
    print("Review order", len(queue), Counter(r[0] for r in queue))
    if args.out:
        checked = list(verify(queue, args.repos))
        with args.out.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(checked)
        print("Verified", len(checked), args.out)


if __name__ == "__main__":
    main()
