"""Check distinct identities, historical comparisons and the public projection with synthetic data."""

import json
import sqlite3
from collections import Counter
from contextlib import closing

import pytest

from gapmech.brief import render
from gapmech.claim_summary import claim_summary, snapshot
from gapmech.native_summary import read_harvest, sha
from gapmech.trait_summary import collect


def save(root, counts, tables, **extra):
    files = {name: b"".join((json.dumps(x) + "\n").encode() for x in rows) for name, rows in tables.items()}
    data = {"queue": "test", "counts": counts, "outputs": {k: sha(v) for k, v in files.items()}}
    data.update(extra)
    key = sha((json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode())
    path = root / key
    path.mkdir()
    (path / "manifest.json").write_text(json.dumps(dict(data, snapshot_id=key)))
    for file, body in files.items():
        (path / file).write_bytes(body)
    return path


def indexes(root):
    work = dict(doi="private", object_sha256="test", record_sha256="test", occurrence_count=2)
    cite = dict(work, claim_key="a" * 64, repository="CultureBotAI/TestMech", role="evidence",
                occurrence_key="1" * 64, support="SUPPORT")
    partial = dict(cite, occurrence_key="2" * 64, support="partial")
    extra = dict(cite, occurrence_key="3" * 64, claim_key="b" * 64, support=None)
    rank = dict(doi="private2", rank=1, additional_claims_if_all_prior_succeed=1,
                cumulative_distinct_claims=1)
    pdf = save(root, dict(verified_pdfs=1, citation_locations=2, distinct_claims=1, potential_claims=1,
                          remaining_priorities=1), {
        "works.jsonl": [work], "citations.jsonl": [cite, partial], "priority.jsonl": [rank],
        "passages.jsonl": [],
    }, ledger="ledger")
    queue = save(root, dict(works=2, occurrences=2, distinct_claim_keys=2), {
        "works.jsonl": [{"doi": "private", "occurrences": [cite]},
                        {"doi": "private2", "occurrences": [extra]}],
    })
    receipt = save(root, {}, {"work-coverage.jsonl": []}, index=queue.name, ledger_sha256="ledger")
    return pdf, queue, receipt


def test_distinct_claims_and_tamper(tmp_path):
    pdf, queue, receipt = indexes(tmp_path)
    report = claim_summary(pdf, queue, receipt)
    assert report["linked"] == 2 and report["pdf_claims"] == report["queued_only"] == 1
    assert report["directions"] == {"support": 1, "partial": 1, "unspecified": 1}
    assert report["claim_citations"] == 3
    wrong = save(tmp_path, {}, {"work-coverage.jsonl": []}, index=queue.name, ledger_sha256="stale")
    with pytest.raises(ValueError, match="ledger"):
        claim_summary(pdf, queue, wrong)
    (pdf / "citations.jsonl").write_bytes(b"")
    with pytest.raises(ValueError, match="digest"):
        snapshot(pdf, {"citations.jsonl"})


def database(tmp_path, partial=False):
    file = tmp_path / "harvest.sqlite3"
    old = dict(mech="TestMech", record_key="d" * 64, discussion_key="1" * 64,
               kind="KNOWLEDGE_GAP", status="OPEN", lane="recorded")
    removed = dict(old, discussion_key="2" * 64)
    added = dict(old, discussion_key="3" * 64, kind="OPEN_QUESTION")
    closed = dict(old, status="RESOLVED")
    with closing(sqlite3.connect(file)) as db:
        db.executescript("""
        CREATE TABLE runs(id, checked_at, stage, outcome, summary);
        CREATE TABLE changes(run_id, key, change, before_row, after_row);
        CREATE TABLE run_policies(run_id, policy);
        CREATE TABLE sources(mech, revision, policy, rows);
        """)
        summary = dict(sources=[dict(mech="TestMech", revision="pin", coverage="complete", items=2)],
                       changes={"added": 1, "changed": 1, "removed": 1}, verified_items=2, retained_items=0)
        for i in (1, 2):
            if partial and i == 2:
                summary["sources"].append(dict(mech="OtherMech", coverage="unavailable"))
                summary["retained_items"] = 1
            outcome = "partial" if partial and i == 2 else "success"
            db.execute("INSERT INTO runs VALUES (?,?,?,?,?)",
                       (i, f"2026-12-0{i}T15:15:00Z", "fleet", outcome, json.dumps(summary)))
            db.execute("INSERT INTO run_policies VALUES (?,?)", (i, "policy"))
        db.execute("INSERT INTO sources VALUES ('TestMech','pin','policy',?)", (json.dumps([closed, added]),))
        db.execute("INSERT INTO sources VALUES ('OtherMech','stale','policy',?)", (json.dumps([old]),))
        for op, a, b in [("added", None, added), ("changed", old, closed), ("removed", removed, None)]:
            db.execute("INSERT INTO changes VALUES (2,?,?,?,?)", (
                (a or b)["discussion_key"], op, a and json.dumps(a), b and json.dumps(b)))
        db.commit()
    return file


def test_only_explicit_resolution_counts(tmp_path):
    db = database(tmp_path)
    before = db.read_bytes()
    gaps, opened = read_harvest(db)
    assert len(opened) == gaps["active"] == 1
    assert gaps["changes"]["day"] == dict(baseline=1, new=1, opened_or_reclassified=0,
                                          removed=1, resolved=1, other_exits=0, persistent=0)
    assert "unavailable" in gaps["changes"]["week"]
    assert db.read_bytes() == before


def test_partial_run(tmp_path):
    gaps, _ = read_harvest(database(tmp_path, partial=True))
    assert "unavailable" in gaps["changes"]["day"]
    assert gaps["retained_excluded"] == 1 and "OtherMech" not in gaps["by_source"]
    with pytest.raises(ValueError, match="Withhold"):
        render({"gaps": gaps, "claims": {}}, public=True)


def test_maintenance_does_not_count_as_movement(tmp_path, monkeypatch):
    from gapmech import gap_policy

    monkeypatch.setattr(gap_policy, "routed_keys", lambda: {("TestMech", k * 64): None for k in "13"})
    report, opened = read_harvest(database(tmp_path))
    assert opened == []
    assert report["native_count"] == report["maintenance"] == 1
    assert report["active"] == report["by_source"]["TestMech"] == 0
    assert report["changes"]["day"] == dict(baseline=1, new=0, opened_or_reclassified=0,
                                            resolved=0, removed=1, other_exits=0, persistent=0)


def test_public_projection(tmp_path):
    gaps, _ = read_harvest(database(tmp_path))
    claims = claim_summary(*indexes(tmp_path))
    claims["as_of"] = "2026-12-01"
    data = {"gaps": gaps, "claims": claims}
    page = render(data, public=True)
    assert "TestMech" in page and "2026-12-01" in page and "2026-12-02" in page
    assert claims["index"] not in page and "private" not in page and "Priority 1" not in page
    assert "Priority 1" in render(data)
    data["traits"] = {"canary": "private"}
    with pytest.raises(ValueError, match="Withhold"):
        render(data, public=True)


def test_traits_separate_evidence_from_edges():
    result = dict(records=0, topics=Counter(), scope=Counter(), missing_reference=0, directions=Counter())
    edge = dict(subject="a", predicate="b", object="c", evidence=[{"reference": "test"}, {"reference": "x"}])
    doc = dict(trait_category="OTHER", causal_graphs=[{"edges": [edge, dict(edge, evidence=[])]}])
    collect(doc, result)
    assert result["topics"]["OTHER"] == 2 and result["scope"]["REVIEW_NEEDED"] == 2
    assert result["directions"]["UNSPECIFIED"] == 2 and result["missing_reference"] == 1
    with pytest.raises(ValueError, match="category"):
        collect(dict(doc, trait_category="unexpected private text"), result)


def test_resolution_reopening_and_archive_between_weekly_endpoints(tmp_path):
    db_path = database(tmp_path)
    with closing(sqlite3.connect(db_path)) as db:
        closed, opened = json.loads(db.execute(
            "SELECT rows FROM sources WHERE mech='TestMech'"
        ).fetchone()[0])
        archived = dict(opened, status="ARCHIVED")
        reopened = dict(closed, status="OPEN")
        before = json.loads(db.execute("SELECT summary FROM runs WHERE id=2").fetchone()[0])
        before["changes"] = {"changed": 2}
        db.execute("INSERT INTO runs VALUES (3,'2026-12-08T15:15:00Z','fleet','success',?)",
                   (json.dumps(before),))
        db.execute("INSERT INTO run_policies VALUES (3,'policy')")
        db.execute("UPDATE sources SET rows=? WHERE mech='TestMech'", (json.dumps([reopened, archived]),))
        for a, b in [(closed, reopened), (opened, archived)]:
            db.execute("INSERT INTO changes VALUES (3,?,'changed',?,?)",
                       (a["discussion_key"], json.dumps(a), json.dumps(b)))
        db.commit()
    g, _ = read_harvest(db_path)
    assert g["changes"]["week"] == dict(baseline=1, new=1, opened_or_reclassified=1, resolved=1,
                                         removed=1, other_exits=1, persistent=0)
