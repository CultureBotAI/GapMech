"""Exercise safe, owner-scoped maintenance routing without touching the live harvest."""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from gapmech.gap_policy import (
    DAILY_REGISTER,
    REGISTER,
    discussion_key,
    load_harvest_routes,
    load_routes,
    project,
)
from gapmech.native_summary import active
from gapmech.validate import research_errors


def test_technical_examples_and_mixed_mention():
    for description in (
        "The schema has no relation that says so.",
        "How should we represent a guidance relation in the schema?",
        "Which relation is missing from the schema?",
        "Which schema field should we add?",
        "How should we correct the synonym?",
        "What is the ontology parent for phagotrophy?",
        "Which identifier names the complex?",
        "Can we retrieve the supplement?",
    ):
        assert research_errors(dict(status="PROPOSED", description=description))
    assert not research_errors(dict(status="DRAFT"))
    assert not research_errors(dict(status="PROPOSED", description=(
        "The schema has no shade field. Does the cooling effect persist after controlling for shade?"
    )))


def test_register_requires_owner_and_unique_public_identity(tmp_path):
    header, first, *_ = REGISTER.read_text().splitlines()
    wrong = first.replace("/CellStructureMech/", "/OtherMech/")
    file = tmp_path / "routes.tsv"
    for bad in (first + "\n" + first, wrong, first.replace("https:", "http:")):
        file.write_text(header + "\n" + bad + "\n")
        with pytest.raises(ValueError, match="issue route"):
            load_routes(file)


def test_daily_route_must_match_source_and_stay_disjoint(tmp_path):
    header, first, _ = DAILY_REGISTER.read_text().splitlines()
    daily = tmp_path / "daily.tsv"
    for bad in (first.replace(".yaml", "-moved.yaml"), first.replace("000737", "000738"),
                first.replace("/TraitMech/", "/OtherMech/"), first.replace("data/traits/", "../")):
        daily.write_text(header + "\n" + bad + "\n")
        with pytest.raises(ValueError, match="daily source|issue route"):
            load_harvest_routes(daily=daily)
    archive = tmp_path / "archive.tsv"
    archive.write_text(REGISTER.read_text() + first.rsplit("\t", 1)[0] + "\n")
    with pytest.raises(ValueError, match="Duplicate daily"):
        load_harvest_routes(archive=archive)
    # A refresh may move the last newer discussions into the archive.
    daily.write_text(header + "\n")
    assert load_harvest_routes(archive=archive, daily=daily) == load_routes(archive)


def test_separate_maintenance_from_research_in_all_348_flags():
    with Path("curation/curation-review-2027-01-01.tsv").open(encoding="utf-8") as stream:
        reviewed = list(csv.DictReader(stream, delimiter="\t"))
    assert len(reviewed) == len({r["id"] for r in reviewed}) == 348
    assert Counter(r["action"] for r in reviewed) == {"owner": 26, "split": 221, "retain": 101}
    assert Counter(r["coverage"] for r in reviewed) == {"archive": 345, "daily": 3}
    routes = load_harvest_routes()
    assert len(routes) == 205
    for r in reviewed:
        if r["action"] == "owner":
            route = routes[r["id"]]
            assert all(route[k] == r[k] for k in ("mech", "record_id", "discussion_id", "reason", "issue"))
            assert ("source_path" in route) == (r["coverage"] == "daily")
        else:
            assert r["id"] not in routes
    tasks = [dict(mech=r["mech"], discussion_key=discussion_key(r["id"]), lane="recorded",
                  kind="KNOWLEDGE_GAP", status="OPEN") for r in reviewed]
    for task, r in zip(tasks, reviewed, strict=True):
        if r["coverage"] == "daily" and r["action"] == "owner":
            parts = ["GapMech.record.v1", r["mech"], routes[r["id"]]["source_path"]]
            raw = json.dumps(parts, separators=(",", ":")).encode()
            task["record_key"] = hashlib.sha256(raw).hexdigest()
    result = project(dict(rows=tasks, count=len(tasks), latest_fleet={}))
    assert result["maintenance"] == 26
    assert result["rows"] == [task for task, r in zip(tasks, reviewed, strict=True) if r["action"] != "owner"]


def test_daily_route_rejects_an_unrelated_or_missing_record():
    uid = next(iter(load_routes(DAILY_REGISTER, daily_only=True)))
    task = dict(mech="TraitMech", discussion_key=discussion_key(uid), lane="recorded",
                kind="KNOWLEDGE_GAP", status="OPEN")
    for invalid in (task, dict(task, record_key="a" * 64)):
        with pytest.raises(ValueError, match="record key"):
            project(dict(rows=[invalid], count=1, latest_fleet={}))
        with pytest.raises(ValueError, match="record key"):
            active(invalid)


def test_project_exact_discussion_without_mutating_history():
    uid = next(k for k, v in load_routes().items() if v["discussion_id"] == "guided_by_mreb")
    task = dict(mech="CellStructureMech", discussion_key=discussion_key(uid), record_key="a" * 64,
                lane="recorded", kind="KNOWLEDGE_GAP", status="OPEN")
    other = dict(task, discussion_key="b" * 64, kind="OPEN_QUESTION")
    candidate = dict(task, discussion_key="c" * 64, lane="candidate")
    original = dict(rows=[task, other, candidate], count=3, latest_fleet={"outcome": "partial"})
    snapshot = json.dumps(original)
    result = project(original)
    assert result == dict(rows=[other], count=1, native_count=3, maintenance=1,
                          candidates=1, latest_fleet={"outcome": "partial"})
    assert not active(task) and active(other) and not active(candidate)
    assert active(dict(task, mech="OtherMech"))
    assert json.dumps(original) == snapshot
    with pytest.raises(ValueError):
        project(dict(original, count=4))
    with pytest.raises(ValueError, match="raw"):
        project(result)
    for bad in (task, dict(other, status="RESOLVED"), dict(other, kind="CURATION_TODO")):
        with pytest.raises(ValueError, match="discussion"):
            project(dict(original, rows=[task, bad], count=2))
