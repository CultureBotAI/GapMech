"""Protect the excerpt boundaries and private JATS verification without downloads."""

import hashlib

import pytest

from scripts.adhoc.mixed_excerpts import SOURCES, passages, read_source


def test_changed_export_requires_review(tmp_path):
    (tmp_path / "PMC5563956.xml").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Source changed"):
        read_source(tmp_path, "28524870")


def test_excerpt_bounds_and_omissions():
    assert passages("α β γ", [(0, 1), (4, 5)]) == "α\n\n[…]\n\nγ"
    for bad in ([], [(-1, 1)], [(1, 1)], [(0, 6)], [(0, 2)]):
        with pytest.raises(ValueError):
            passages("α β γ", bad)
    long = " ".join(["word"] * 26)
    with pytest.raises(ValueError):
        passages(long, [(0, len(long))])


def test_paragraph_extraction_keeps_inline_text_and_omits_tables(tmp_path, monkeypatch):
    pmid = "38273328"
    source = f"""<article xmlns:xlink="http://www.w3.org/1999/xlink"><front>
    <journal-meta><journal-title-group><journal-title>Journal</journal-title></journal-title-group>
    </journal-meta><article-meta>
    <article-id pub-id-type="doi">10.1186/s40168-023-01704-w</article-id>
    <article-id pub-id-type="pmid">{pmid}</article-id>
    <article-id pub-id-type="pmcid">PMC10811913</article-id>
    <title-group><article-title>Example</article-title></title-group>
    <contrib-group><contrib contrib-type="author"><name><surname>Example</surname></name></contrib>
    </contrib-group><pub-date><year>2024</year></pub-date>
    <permissions><license xlink:href="https://creativecommons.org/licenses/by/4.0/"/></permissions>
    </article-meta></front><body><p>one <italic>two</italic> three</p>
    <table-wrap><p>omitted</p></table-wrap><p>{"text " * 2100}</p></body></article>""".encode()
    (tmp_path / "PMC10811913.xml").write_bytes(source)
    monkeypatch.setitem(SOURCES, pmid, ("PMC10811913", hashlib.sha256(source).hexdigest(),
                                        [(0, 3), (8, 13)]))
    item, _ = read_source(tmp_path, pmid)
    assert item.content.startswith("one two three\n\ntext ")
    assert "omitted" not in item.content
