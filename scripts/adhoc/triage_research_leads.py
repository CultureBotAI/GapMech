"""2027-01-01 GapMech research priorities. Reconcile a filtered local gaps
export to committed discussions, checking current status against local
origin/main. Print coverage and write only private, ignored screening notes.
Use --plan first, then --only with one repo-relative record path. After a
full run, use --queue to apply editorial decisions to the saved screen.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path
from urllib.parse import quote

import yaml

ROOTS = {
    "CellStructureMech": ("data/structures",),
    "CommunityMech": ("kb/communities", "data/isolates"),
    "NaturalProductMech": ("data/natural_products",),
    "TraitMech": ("data/traits",),
}
DECISIONS = Path("curation/research-priorities-2027-01-01.tsv")
REVIEWED = {
    "CellStructureMech": "7e278cdc19d4a31c731dcc4d8e042231f2930e3b",
    "CommunityMech": "3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7",
    "NaturalProductMech": "aab2ed3f1a8438a2dcd3f26a46fc130c79441815",
    "TraitMech": "f9a323c34de9b2d43494cbdb067bee7115fc5dbe",
}

# Reading order only. These signals never determine scientific importance.
CHECKS = [
    ("Check disagreement", r"\b(discrepanc\w*|contradict\w*|conflict\w*|inconsisten\w*|corrigendum)\b"),
    ("Separate curation", r"\b(provenance|canonical|curat\w*|schema|accession\w*|identifier\w*|"
                           r"mapping|ontology|paywall\w*|full[- ]text|nomenclatur\w*)\b"),
    ("Check generality", r"\b(breadth|taxon.specific|generali[sz]\w*|universal|species.wide|"
                         r"transferab\w*|strain.specific|extrapolat\w*)\b"),
    ("Check causality", r"\b(mediat\w*|caus\w*|correlat\w*|associat\w*|confound\w*|"
                        r"infer\w*|explain\w*|predict\w*)\b"),
]


def review_action(row):
    text = row["prompt"] + " " + (row["rationale"] or "")
    for label, pattern in CHECKS:
        if re.search(pattern, text, flags=re.I):
            return label
    return "Read evidence"


def write_queue(screened, export, decisions, out):
    """Never carry a manual rank onto a missing, changed or differently scoped row."""
    wanted = {r["discussion_key"]: r for r in export["rows"]}
    if len(screened) != len(wanted):
        raise ValueError("Wrong screen population")
    with decisions.open(encoding="utf-8") as file:
        picks = list(csv.DictReader(file, delimiter="\t"))
    keys = ("mech", "record", "discussion")
    keep = {tuple(d[k] for k in keys): d for d in picks}
    if len(keep) != len(picks):
        raise ValueError("Duplicate priority")
    by_source = {s["mech"]: s["revision"] for s in export["latest_fleet"]["sources"] if s.get("revision")}
    output = []
    for row in screened:
        owner, path, pin = row["owner"], row["path"], row["revision"]
        key = owner, row["record"], row["discussion"]
        stable = "gap-" + digest("culturebotai/" + owner.lower(), path, *key[1:])
        original = wanted.pop(digest("GapMech.discussion.v1", stable), None)
        if (not original or original["record_key"] != digest("GapMech.record.v1", owner, path)
                or original["mech"] != owner or original["status"] != row["status"]
                or original["kind"] != row["kind"]):
            raise ValueError("Screen and harvest disagree")
        if pin != by_source[owner] or pin != REVIEWED[owner] or row["current"] != "same":
            raise ValueError("Changed source requires fresh review")
        pick = keep.pop(key, None)
        action = review_action(row)
        priority, note = "", ""
        if pick:
            priority, note = pick["priority"], pick["decision"]
            action = "Next review" if priority == "next" else "Shortlist"
        source = f"https://github.com/CultureBotAI/{owner}/blob/{pin}/{quote(path)}"
        output.append((action, priority, *key, note, source))
    if keep or wanted:
        raise ValueError("Unmatched selection or lead")
    counts = Counter(r[0] for r in output)
    with out.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("review", "rank", *keys, "decision", "source"))
        writer.writerows(sorted(output, key=lambda r: (r[1] == "", r[1], r[0], r[2:])))
    print("Review queue", len(output), counts)


def digest(*parts):
    raw = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def git(repo, *args):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_NO_REPLACE_OBJECTS="1")
    return subprocess.check_output(["git", "-C", repo, *args], env=env)


def plan(export, repos):
    rows = export["rows"]
    if (len(rows) != export["count"] or len(rows) + export["maintenance"] + export["candidates"]
            != export["native_count"] or len({r["discussion_key"] for r in rows}) != len(rows)):
        raise ValueError("Inconsistent counts or repeated discussion key")
    sources = {s["mech"]: s for s in export["latest_fleet"]["sources"]}
    by_record = {}
    for row in rows:
        if (row["mech"] not in ROOTS or row["lane"] != "recorded"
                or row["status"] not in ("OPEN", "UNDER_DISCUSSION")
                or row["kind"] not in ("KNOWLEDGE_GAP", "OPEN_QUESTION")):
            raise ValueError("Out-of-scope row")
        by_record.setdefault(row["record_key"], []).append(row)
    files = []
    for owner, root in ROOTS.items():
        source = sources[owner]
        pin, repo = source["revision"], repos / owner
        if source["coverage"] != "complete" or not re.fullmatch(r"[0-9a-f]{40}", pin):
            raise ValueError("Verify source coverage and pin")
        head = git(repo, "rev-parse", "origin/main").decode().strip()
        names = git(repo, "ls-tree", "-r", "-z", "--name-only", pin, "--", *root).decode().split("\0")
        for path in names:
            key = digest("GapMech.record.v1", owner, path)
            if key in by_record:
                files.append((repo, pin, head, path, by_record.pop(key)))
    if by_record:
        missing = Counter(rows[0]["mech"] for rows in by_record.values())
        raise ValueError(f"Unmatched local record keys {missing}")
    return files


def discussions(repo, pin, path, raw):
    doc = yaml.load(raw, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    owner = repo.name
    identity = doc["id" if owner == "CommunityMech" else "identifier"]
    for d in doc.get("discussions") or []:
        name = d["discussion_id"]
        stable = "gap-" + digest("culturebotai/" + owner.lower(), path, identity, name)
        key = digest("GapMech.discussion.v1", stable)
        refs = sorted({e["reference"] for e in d.get("evidence") or []
                       if isinstance(e, dict) and e.get("reference")})
        yield key, dict(owner=owner, revision=pin, path=path, record=identity, discussion=name,
                        status=d.get("status"), kind=d.get("kind"), prompt=d.get("prompt", ""),
                        rationale=d.get("rationale", ""), refs=refs)


def screen(repo, pin, head, path, wanted, changed):
    native = dict(discussions(repo, pin, path, git(repo, "show", f"{pin}:{path}")))
    if path in changed:
        current = (dict(discussions(repo, head, path, git(repo, "show", f"{head}:{path}")))
                   if git(repo, "ls-tree", head, "--", path) else {})
    else:
        current = native
    for row in wanted:
        key = row["discussion_key"]
        d = native[key]
        if any(row[k] != d[k] for k in ("kind", "status")) or d["owner"] != row["mech"]:
            raise ValueError("Stale classification")
        now = current.get(key)
        comparison = ("absent" if not now else "changed" if any(
            now[k] != d[k] for k in ("kind", "status", "prompt", "rationale", "refs")
        ) else "same")
        yield dict(d, current=comparison, head=head)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("repos", type=Path)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--only")
    parser.add_argument("--out", default="screen")
    parser.add_argument("--queue", action="store_true")
    args = parser.parse_args()
    export = json.loads(args.export.read_bytes())
    files = plan(export, args.repos)
    print("Records", len(files), "leads", sum(len(f[-1]) for f in files))
    if args.plan:
        return
    if not re.fullmatch(r"[a-z0-9_-]+", args.out):
        raise ValueError("Use a short output stem")
    os.umask(0o077)
    out = Path(".temp") / (args.out + ".jsonl")
    if args.queue:
        if args.only:
            parser.error("Use the complete screen to make a queue")
        screened = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
        heads = {repo.name: head for repo, _, head, _, _ in files}
        if any(heads[row["owner"]] != row["head"] for row in screened):
            raise ValueError("Refresh the screen after fetching a new source revision")
        write_queue(screened, export, DECISIONS, out.with_suffix(".tsv"))
        return
    if args.only:
        files = [f for f in files if f[3] == args.only]
        if len(files) != 1:
            raise ValueError("Expected a single matching input record")
    diff, results = {}, []
    for repo, pin, head, path, rows in files:
        if repo not in diff:
            diff[repo] = set(git(repo, "diff", "--no-renames", "--name-only", "-z", pin, head,
                                 "--", *ROOTS[repo.name]).decode().split("\0"))
        results.extend(screen(repo, pin, head, path, rows, diff[repo]))
    out.parent.mkdir(exist_ok=True, mode=0o700)
    with out.open("x", encoding="utf-8") as stream:
        for item in results:
            print(json.dumps(item, ensure_ascii=False, default=str), file=stream)
    print("Checked", len(results), Counter((d["owner"], d["current"]) for d in results))


if __name__ == "__main__":
    main()
