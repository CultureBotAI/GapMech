"""Count explicit TraitMech edge assertions at the same pinned commit as the harvest."""

import json
import os
import subprocess
from collections import Counter

import yaml

from .native_summary import require, sha

SCHEMA = "46c47fc627b80ccbba1e8ab3fb6f2aee93bc2aef7aaf72fe9aadc3257f2c02dd"
TOPICS = {
    "ECOLOGY", "ENVIRONMENT", "MORPHOLOGY", "PHYSIOLOGY", "METABOLISM", "GENOMICS", "DETECTION",
    "QUANTITATIVE_PROPERTY", "OBSERVATION", "UPPER", "OTHER", "UNCLASSIFIED",
}


def collect(doc, result):
    """The record, graph and edge position identify one assertion at this revision."""
    category = doc.get("trait_category") or "UNCLASSIFIED"
    require(category in TOPICS, "Unexpected trait category")
    result["records"] += 1
    for graph in doc.get("causal_graphs") or []:
        scope = graph.get("scope_status") or "REVIEW_NEEDED"
        require(scope in {"REVIEW_NEEDED", "MECHANISTIC", "NONMECHANISTIC"}, "Unexpected scope")
        for edge in graph.get("edges") or []:
            require(all(edge.get(k) for k in ("subject", "predicate", "object")), "Incomplete edge")
            result["topics"][category] += 1
            result["scope"][scope] += 1
            evidence = edge.get("evidence") or []
            result["missing_reference"] += int(not any(e.get("reference") for e in evidence))
            for item in evidence:
                result["directions"][str(item.get("supports") or "UNSPECIFIED").upper()] += 1


def traits(repo, pin, opened, only=None):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1", GIT_ALLOW_PROTOCOL="")

    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], env=env)

    require(len(pin) == 40 and all(c in "0123456789abcdef" for c in pin), "Invalid trait pin")
    require(sha(git("show", pin + ":src/traitmech/schema/traitmech.yaml")) == SCHEMA,
            "Review the TraitMech schema change")
    paths = [p.decode() for p in git("ls-tree", "-rz", "--name-only", pin, "data/traits").split(b"\0")
             if p.endswith((b".yaml", b".yml"))]
    if only:
        require(only in paths, "Unknown canary record")
        paths = [only]
    require(paths, "No trait records")
    result = dict(pin=pin, canary=only, records=0, topics=Counter(), scope=Counter(), missing_reference=0,
                  directions=Counter(), co_located=0)
    keys = {x["record_key"] for x in opened if x["mech"] == "TraitMech"}
    # Git reads the committed blobs. Neither working files nor a network are consulted.
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    with subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], env=env, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        try:
            for path in paths:
                require("\n" not in path, "Invalid path")
                proc.stdin.write(f"{pin}:{path}\n".encode())
                proc.stdin.flush()
                _, kind, size = proc.stdout.readline().split()
                require(kind == b"blob", "Missing trait record")
                doc = yaml.load(proc.stdout.read(int(size)), Loader=loader)
                require(proc.stdout.read(1) == b"\n", "Incomplete blob")
                before = sum(result["topics"].values())
                collect(doc, result)
                key = sha(json.dumps(["GapMech.record.v1", "TraitMech", path],
                                     separators=(",", ":"), ensure_ascii=False).encode())
                result["co_located"] += int(key in keys and sum(result["topics"].values()) > before)
        finally:
            proc.stdin.close()
        require(proc.wait() == 0, "Git batch failed")
    return result
