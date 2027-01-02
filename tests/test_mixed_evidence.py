"""Protect the January primary review and private, resumable lookup boundary."""

import csv
import hashlib
import json
import re
from pathlib import Path
from subprocess import CompletedProcess

import pytest

from scripts.adhoc import check_mixed_sources as review

SOURCES = Path("docs/mixed-sources-2027-01-01.tsv")
PAGE = Path("docs/mixed-evidence.md")


def test_sources_are_attached_to_the_correct_draft():
    with SOURCES.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert len({r["doi"] for r in rows}) == len({r["pmid"] for r in rows}) == len(rows) == 11
    assert all(re.fullmatch(r"[1-9][0-9]+", r["pmid"]) for r in rows)
    page = PAGE.read_text(encoding="utf-8")
    assert f"]({SOURCES.name})" in page
    sections = re.split(r"^## (\d+)\. ", page, flags=re.M)
    assert sections[1::2] == list("12345678")
    for rank, section in zip(sections[1::2], sections[2::2], strict=True):
        expected = [r["doi"] for r in rows if r["priority"] == rank]
        assert expected and re.findall(r"\(https://doi.org/([^)]+)\)", section) == expected
        assert section.count("?") == 1


def test_library_receipt_is_verified_on_resume(tmp_path, monkeypatch):
    doi = "10.1234/test"
    pdf = tmp_path / "local"
    pdf.write_bytes(b"test object")
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    receipt = dict(status="ok", local_path=str(pdf), object_sha256=digest)
    calls = []

    def fake(command, **kwargs):
        calls.append(command)
        return CompletedProcess(command, 0, json.dumps(receipt).encode(), b"")

    monkeypatch.setattr(review.subprocess, "run", fake)
    review.lookup(doi, tmp_path)
    review.lookup(doi, tmp_path)
    assert calls == [[str(review.CLIENT), "get", "--id", "doi:" + doi, "--kind", "pdf"]]
    pdf.write_bytes(b"changed")
    with pytest.raises(ValueError, match="digest"):
        review.lookup(doi, tmp_path)


@pytest.mark.parametrize(("code", "result"), [
    (1, {"status": "missing"}),
    (1, {"status": "missing", "verified_snapshot": "unknown"}),
    (1, {"status": "missing", "verified_snapshot": {"node": ""}}),
    (1, {"status": "missing", "verified_snapshot": {"node": "a" * 64, "peer": "x" * 64}}),
    (3, {"status": "pending"}),
    (4, {"status": "ambiguous"}),
    (1, {"status": "network_unavailable"}),
])
def test_lookup_never_records_uncertain_outcomes(tmp_path, monkeypatch, code, result):
    def fake(command, **kwargs):
        return CompletedProcess(command, code, b"", json.dumps(result).encode())

    monkeypatch.setattr(review.subprocess, "run", fake)
    with pytest.raises(ValueError):
        review.lookup("10.1234/test", tmp_path)
    assert not list(tmp_path.iterdir())


def test_verified_miss_checked_again_on_resume(tmp_path, monkeypatch):
    receipt = {"status": "missing", "verified_snapshot": {"node": "a" * 64}}

    def fake(command, **kwargs):
        return CompletedProcess(command, 1, b"", json.dumps(receipt).encode())

    monkeypatch.setattr(review.subprocess, "run", fake)
    review.lookup("10.1234/test", tmp_path)
    path, = tmp_path.iterdir()
    saved = json.loads(path.read_text())
    assert saved["verified_snapshot"] == receipt["verified_snapshot"]
    saved["verified_snapshot"]["node"] = "truncated"
    path.write_text(json.dumps(saved))
    with pytest.raises(ValueError, match="Unverified"):
        review.lookup("10.1234/test", tmp_path)
