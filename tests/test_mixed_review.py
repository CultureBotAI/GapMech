"""Keep the review order, question drafts and pinned discussions in agreement."""

import csv
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote

import pytest

from gapmech.gap_policy import load_harvest_routes
from scripts.adhoc import prioritize_mixed as mixed
from scripts.adhoc.triage_research_leads import DECISIONS, REVIEWED

QUEUE = Path("docs/mixed-review-2027-01-01.tsv")
PAGE = Path("docs/mixed-review.md")


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def test_only_mixed_discussions_are_queued_once():
    selected = {(r["mech"], r["record_id"], r["discussion_id"]): r["id"]
                for r in read(mixed.REVIEW) if r["action"] == "split"}
    queue = read(QUEUE)
    assert len(queue) == len(selected) == 221
    assert {(r["mech"], r["record"], r["discussion"]) for r in queue} == selected.keys()
    assert set(selected.values()).isdisjoint(load_harvest_routes())
    assert all((r["mech"], r["record"], r["discussion"]) not in selected for r in read(DECISIONS))
    assert Counter(r["mech"] for r in queue) == {"CommunityMech": 12, "TraitMech": 209}
    assert [r["priority"] for r in queue] == [str(i) for i in range(1, 9)] + [
        "next"] * 12 + ["evidence"] * 57 + ["annotation"] * 144
    assert sum("database model" in r["review_focus"] for r in queue) == 65
    for entry, expected in zip(queue, mixed.plan(), strict=True):
        rank, owner, record, name, focus, path = expected
        base = f"https://github.com/CultureBotAI/{owner}/blob/{REVIEWED[owner]}/{quote(path)}"
        assert tuple(entry) == mixed.HEADER
        assert tuple(entry.values())[:-1] == (rank, owner, record, name, focus)
        assert re.fullmatch(re.escape(base) + r"#L[1-9][0-9]*", entry["source"])


def test_draft_questions_link_to_the_ranked_discussions():
    page = PAGE.read_text(encoding="utf-8")
    rows = read(QUEUE)
    assert f"]({QUEUE.name})" in page
    assert re.findall(r"\]\((https://github.com/CultureBotAI/\w+Mech/blob/[^)]+)\)", page) == [
        r["source"] for r in rows[:20]
    ]
    first, rest = page.split("## Twelve questions")
    assert re.findall(r"^### (\d+)\.", first, re.M) == [str(i) for i in range(1, 9)]
    assert len(re.findall(r"\*\*[^*?]+\?\*\*", first)) == 8
    assert len(re.findall(r"^\| \[.+?\]\(.+?\) \| [^|?]+\? \|", rest, re.M)) == 12


def test_source_recheck_keeps_siblings_distinct_and_rejects_drift(tmp_path, monkeypatch):
    path = "kb/communities/example.yaml"
    raw = b"""id: example
discussions:
- discussion_id: sibling
  kind: OPEN_QUESTION
  status: OPEN
  prompt: 'Unrelated?'
- discussion_id: focus
  kind: KNOWLEDGE_GAP
  status: OPEN
  prompt: 'Which outcome changes?'
  rationale: 'Reported comparison'
"""
    queue = [("1", "CommunityMech", "example", "focus", "Separate the outcome.", path)]

    def git(repo, op, spec):
        if op == "rev-parse":
            return b"a" * 40
        return current if spec.startswith("a" * 40) else raw

    monkeypatch.setattr(mixed, "git", git)
    current = raw.replace(b"Unrelated?", b"Another wording?")
    result, = mixed.verify(queue, tmp_path)
    assert result[-1].endswith("example.yaml#L7")
    for altered in (raw.replace(b"Reported", b"Disputed"), raw.replace(b"OPEN\n", b"RESOLVED\n"),
                    raw.replace(b"outcome", b"quantity"), raw.replace(b"focus", b"moved")):
        current = altered
        with pytest.raises(ValueError):
            list(mixed.verify(queue, tmp_path))
