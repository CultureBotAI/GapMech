"""Exercise safe, owner-scoped maintenance routing without touching the live harvest."""

import json

import pytest

from gapmech.gap_policy import REGISTER, discussion_key, load_routes, project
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
