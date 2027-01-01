"""Check extraction boundaries with synthetic text and no publication downloads."""

import hashlib

import pytest
from linkml_reference_validator.cache import cache_filename
from linkml_reference_validator.etl.reference_fetcher import ReferenceFetcher
from linkml_reference_validator.models import ReferenceContent, ReferenceValidationConfig

from scripts.adhoc import priority_excerpts


def test_extract_checks_original_bytes(tmp_path, monkeypatch):
    ref = "PMID:12345678"
    writer = ReferenceFetcher(ReferenceValidationConfig(cache_dir=tmp_path))
    writer._save_to_disk(ReferenceContent(
        reference_id=ref, content_type="full_text", title="Synthetic title",
        content="Private prefix. Test excerpt. Private suffix.",
    ))
    source = tmp_path / cache_filename(ref)
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    start = raw.index(b"Test excerpt.")
    monkeypatch.setitem(priority_excerpts.SOURCES, ref, (digest, [(start, start + 13)]))
    result = priority_excerpts.extract(tmp_path, ref)
    assert result.content_type == "excerpt"
    assert result.content == "Test excerpt."
    assert source.read_bytes() == raw
    source.write_bytes(raw + b"new revision")
    with pytest.raises(ValueError, match="changed source"):
        priority_excerpts.extract(tmp_path, ref)
