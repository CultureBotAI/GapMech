"""Check the dated research review without accessing the local harvest or papers."""

import csv
import re
from decimal import Decimal
from pathlib import Path

import pytest

from scripts.adhoc import triage_research_leads as review

PAGE = Path("docs/research-priorities.md")


def test_editorial_selection():
    local_register = review.DECISIONS.relative_to(PAGE.parent)
    assert f"[review list]({local_register})" in PAGE.read_text()
    with review.DECISIONS.open(encoding="utf-8") as stream:
        picks = list(csv.DictReader(stream, delimiter="\t"))
    assert [p["priority"] for p in picks] == [str(i) for i in range(1, 9)] + ["next"] * 8
    assert len({(p["mech"], p["record"], p["discussion"]) for p in picks}) == 16
    assert all(p["decision"] for p in picks)
    cards = re.split(r"^## \d+\. ", PAGE.read_text(), flags=re.M)[1:]
    assert len(cards) == 8
    for pick, card in zip(picks[:8], cards, strict=True):
        mech = pick["mech"]
        assert f"/{mech}/blob/{review.REVIEWED[mech]}/" in card
        assert ".yaml#L" in card


def test_yield_differences_are_from_table_means():
    # Test arithmetic only. The second field comparator remains disputed.
    rows = [r for r in PAGE.read_text().splitlines() if r.startswith(("| Hohhot |", "| Hulunbuir |"))]
    assert len(rows) == 2 and "**CC**" in rows[1]
    for row in rows:
        values = [v.strip().replace(",", "").rstrip("%") for v in row.split("|")[3:7]]
        base, combined, delta, percentage = map(Decimal, values)
        assert delta == combined - base
        assert percentage == round(100 * delta / base, 2)


def test_exact_identity_and_changed_question(tmp_path):
    owner, path = "CommunityMech", "kb/communities/example.yaml"
    pin = review.REVIEWED[owner]
    raw = b"""id: example
discussions:
- {discussion_id: first, status: OPEN, kind: KNOWLEDGE_GAP, prompt: 'Which response?'}
- {discussion_id: second, status: OPEN, kind: KNOWLEDGE_GAP, prompt: 'Which response?'}
"""
    screened, rows = [], []
    for key, row in review.discussions(Path(owner), pin, path, raw):
        screened.append(dict(row, current="same"))
        rows.append(dict(mech=owner, status="OPEN", kind="KNOWLEDGE_GAP", discussion_key=key,
                         record_key=review.digest("GapMech.record.v1", owner, path)))
    picks = tmp_path / "decisions.tsv"
    picks.write_text("priority\tmech\trecord\tdiscussion\tdecision\n1\tCommunityMech\texample\tfirst\tReview\n")
    export = dict(rows=rows, latest_fleet=dict(sources=[dict(mech=owner, revision=pin)]))
    out = tmp_path / "review.tsv"
    review.write_queue(screened, export, picks, out)
    with out.open() as stream:
        queue = list(csv.DictReader(stream, delimiter="\t"))
    assert [(r["discussion"], r["rank"]) for r in queue] == [("first", "1"), ("second", "")]
    screened[0]["current"] = "changed"
    with pytest.raises(ValueError, match="Changed source"):
        review.write_queue(screened, export, picks, tmp_path / "stale.tsv")
    assert not (tmp_path / "stale.tsv").exists()
    with pytest.raises(ValueError, match="Wrong screen"):
        review.write_queue(screened[1:], export, picks, tmp_path / "partial.tsv")
