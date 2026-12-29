"""Read content-addressed claim and queue snapshots without moving source text or PDFs."""

import json
from collections import Counter, defaultdict

from .native_summary import HEX, MECH, require, sha


def snapshot(directory, required):
    manifest = json.loads((directory / "manifest.json").read_bytes())
    identity = manifest.pop("snapshot_id")
    encoded = json.dumps(manifest, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"
    require(identity == directory.name == sha(encoded.encode()), "Snapshot identity mismatch")
    require(not any(manifest.get(k) for k in ("canary", "canary_doi")), "Canary is incomplete")
    require(required <= manifest["outputs"].keys(), "Missing snapshot tables")
    tables = {}
    for name, expected in manifest["outputs"].items():
        require("/" not in name and name not in (".", ".."), "Bad table name")
        raw = (directory / name).read_bytes()
        require(sha(raw) == expected, "Snapshot table digest mismatch")
        if name in required:
            tables[name] = [json.loads(line) for line in raw.splitlines()]
    return manifest, tables


def claim_summary(index, queue, coverage):
    pdf, tables = snapshot(index, {"works.jsonl", "citations.jsonl", "priority.jsonl", "passages.jsonl"})
    native, source = snapshot(queue, {"works.jsonl"})
    receipt, _ = snapshot(coverage, {"work-coverage.jsonl"})
    require(pdf["queue"] == native["queue"] == receipt["queue"]
            and receipt["index"] == queue.name and receipt["ledger_sha256"] == pdf["ledger"],
            "Claim index or ledger does not match coverage receipt")
    works = {w["doi"]: w for w in tables["works.jsonl"]}
    require(len(works) == len(tables["works.jsonl"]) == pdf["counts"]["verified_pdfs"], "PDF count")
    uses, owners, labels, candidates = {}, {}, defaultdict(set), defaultdict(set)
    covered, queued = set(), set()

    def add(row, doi, linked):
        occ, key = row["occurrence_key"], row["claim_key"]
        require(HEX.fullmatch(occ), "Invalid citation key")
        repo = row["repository"]
        require(repo.startswith("CultureBotAI/") and MECH.fullmatch(repo.removeprefix("CultureBotAI/")),
                "Invalid claim repository")
        direction = str(row.get("support") or "unspecified").lower()
        require(direction in {"support", "partial", "refute", "context_only", "unspecified"},
                "Unrecognized source evidence direction")
        value = (key, repo, direction, doi, row["role"])
        require(uses.setdefault(occ, value) == value, "Conflicting citation at two checkpoints")
        if key is None:
            return
        require(HEX.fullmatch(key) and owners.setdefault(key, repo) == repo, "Claim identity mismatch")
        labels[key].add(direction)
        if linked:
            covered.add(key)
        else:
            queued.add(key)
            candidates[doi].add(key)

    for row in tables["citations.jsonl"]:
        work = works[row["doi"]]
        require(row["object_sha256"] == work["object_sha256"]
                and row["record_sha256"] == work["record_sha256"], "Different PDF receipt")
        add(row, row["doi"], True)
    citations = Counter(v[3] for v in uses.values())
    require(all(citations[doi] == w["occurrence_count"] for doi, w in works.items()),
            "Citation receipt mismatch")
    linked_works = len({v[3] for v in uses.values() if v[0]})
    require(len(uses) == len(tables["citations.jsonl"]) == pdf["counts"]["citation_locations"]
            and len(covered) == pdf["counts"]["distinct_claims"], "Invalid PDF claim counts")
    queue_keys = set()
    require(len({entry["doi"] for entry in source["works.jsonl"]})
            == len(source["works.jsonl"]) == native["counts"]["works"], "Queue work count mismatch")
    for entry in source["works.jsonl"]:
        for row in entry["occurrences"]:
            require(row["occurrence_key"] not in queue_keys, "Duplicate queued occurrence")
            queue_keys.add(row["occurrence_key"])
            add(row, entry["doi"], False)
    require(len(queue_keys) == native["counts"]["occurrences"]
            and len(queued) == native["counts"]["distinct_claim_keys"], "Invalid native claim counts")
    # Reproduce incremental coverage without exporting any DOI or claim locator.
    reached, priorities, ranked = set(), [], set()
    for position, row in enumerate(tables["priority.jsonl"], 1):
        require(row["doi"] in candidates and row["doi"] not in ranked, "Unexpected ranked DOI")
        ranked.add(row["doi"])
        remaining = candidates[row["doi"]] - covered
        gain = len(remaining - reached)
        reached |= remaining
        require(row["rank"] == position and row["additional_claims_if_all_prior_succeed"] == gain
                and len(reached) == row["cumulative_distinct_claims"], "Ranking does not match citations")
        priorities.append({"rank": position, "additional": gain, "cumulative": len(reached)})
    require(len(reached) == pdf["counts"]["potential_claims"]
            and len(priorities) == pdf["counts"]["remaining_priorities"], "Priority total mismatch")
    return {
        "index": index.name, "queue_index": queue.name, "coverage": coverage.name,
        "works": len(works), "pdf_claims": len(covered),
        "linked_works": linked_works, "linked": len(owners), "queued_only": len(queued - covered),
        "by_source": Counter(
            repo.split("/")[1] for repo in owners.values()
        ),
        "claim_citations": sum(bool(v[0]) for v in uses.values()),
        "directions": Counter(v[2] for v in uses.values() if v[0]),
        "refuted": sum("refute" in directions for directions in labels.values()),
        "opposed": sum({"refute", "support"} <= directions for directions in labels.values()),
        "priorities": priorities, "potential": len(reached),
        "passage_checks": Counter(r["match"] for r in tables["passages.jsonl"]),
    }
