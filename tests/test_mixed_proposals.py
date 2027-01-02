"""Check the three January proposals against the review and local evidence."""

import csv
from pathlib import Path

import pytest
import yaml
from linkml_reference_validator.etl.reference_fetcher import ReferenceFetcher
from linkml_reference_validator.models import ReferenceValidationConfig

from scripts.adhoc.mixed_excerpts import SOURCES


def reviewed(table, rank):
    with Path(f"docs/mixed-{table}-2027-01-01.tsv").open(encoding="utf-8") as stream:
        row, = (r for r in csv.DictReader(stream, delimiter="\t") if r["priority"] == rank)
    return row


@pytest.mark.parametrize(("rank", "stem"), [
    ("3", "recycling_of_prey_carbon_in_ochromonas_bg_1"),
    ("6", "metabolite_exchange_between_neighboring_cells_in_the_alum_rock_ms4_biofilm"),
    ("7", "timing_of_membrane_curvature_and_silica_pore_formation_in_diatom_valves"),
])
def test_record_matches_discussion_and_verified_passages(rank, stem):
    lead = reviewed("review", rank)
    paper = reviewed("sources", rank)
    path = Path("data/knowledge_gaps") / f"{stem}.yaml"
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    for key in ("record", "discussion", "source"):
        assert lead[key] in record["notes"]
    page = Path("docs/mixed-evidence.md").read_text(encoding="utf-8")
    row, = (line for line in page.splitlines() if f"](records/records/{stem}.html)" in line)
    assert row.startswith(f"| {rank} |") and f"]({lead['source']})" in row
    assert record["description"].count("?") == 1
    assert record["curation_history"][0]["action"] == "CREATE"
    assert record["curation_history"][0]["llm_assisted"] is True
    assert record["status"] != "DRAFT"
    ref = "PMID:" + paper["pmid"]
    evidence, = (e for e in record["description_evidence"] if e["reference"] == ref)
    fetcher = ReferenceFetcher(ReferenceValidationConfig(cache_dir=Path("references_cache").resolve()))
    cached = fetcher._load_from_disk(ref)
    assert paper["pmid"] in SOURCES
    assert cached and cached.content_type == "excerpt"
    assert (cached.reference_id, cached.doi, cached.title) == (ref, paper["doi"], evidence["reference_title"])
    parts = cached.content.split("\n\n[…]\n\n")
    assert len(parts) == 2 and len(" ".join(parts).split()) <= 25
    assert " ... ".join(parts) == evidence["snippet"]
