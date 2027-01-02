"""2027-01-01 GapMech follow-up to #53. Verify private Europe PMC JATS for
the three proposals. Produce contact-free reading copies, full private validator
caches and reviewed short excerpts. No record or snippet is an input.
"""

import argparse
import csv
import hashlib
import re
from pathlib import Path

from linkml_reference_validator.etl.extract.xml import XMLExtractor
from linkml_reference_validator.etl.reference_fetcher import ReferenceFetcher
from linkml_reference_validator.models import ReferenceContent, ReferenceValidationConfig
from lxml import etree

SOURCES = {
    "28524870": ("PMC5563956", "11ec3ce99afe1eac929f0e901b68a91369016fdd3a6c769def08cb92cbe87149",
                 [(33682, 33724), (37463, 37554)]),
    "38273328": ("PMC10811913", "09a2d4f1d6d96b23af8f3d15619852e2f7953caa7aa15f954e71f6db8019b541",
                 [(52713, 52799), (52962, 53032)]),
    "39251596": ("PMC11385223", "7621599f1b24d49735667b034c7009199ba6f818871cee7d87de87544d4ac39d",
                 [(7628, 7663), (24149, 24238)]),
}


def words(node):
    return " ".join("".join(node.itertext()).split())


def read_source(root, pmid):
    pmc, digest, _ = SOURCES[pmid]
    with Path("docs/mixed-sources-2027-01-01.tsv").open(encoding="utf-8") as stream:
        doi, = (r["doi"] for r in csv.DictReader(stream, delimiter="\t") if r["pmid"] == pmid)
    raw = (root / f"{pmc}.xml").read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Source changed. Review the article and excerpt positions again.")
    doc = etree.fromstring(raw, parser=etree.XMLParser(resolve_entities=False, no_network=True))
    meta = doc.find("front/article-meta")
    for key, value in (("doi", doi), ("pmid", pmid), ("pmcid", pmc)):
        actual = meta.findtext(f"article-id[@pub-id-type='{key}']")
        if actual != value:
            raise ValueError(f"Check {key} for {pmid}")
    license_node = meta.find("permissions/license")
    if license_node is None:
        raise ValueError("Missing article license")
    href = "{http://www.w3.org/1999/xlink}href"
    license_url = license_node.get(href) or next(
        (link.get(href) for link in license_node.iter("ext-link")
         if "creativecommons.org/licenses/" in link.get(href, "")), ""
    )
    if not re.fullmatch(r"https?://creativecommons.org/licenses/(?:by|by-nc-sa)/4.0/", license_url):
        raise ValueError("Review reuse terms")
    title = words(meta.find("title-group/article-title"))
    authors = [" ".join(filter(None, [n.findtext("given-names"), n.findtext("surname")]))
               for n in meta.xpath("./contrib-group/contrib[@contrib-type='author' or "
                                   "(not(@contrib-type) and ../@content-type='author')]/name")]
    journal = doc.findtext("front/journal-meta/journal-title-group/journal-title")
    year = meta.findtext("pub-date/year")
    if pmid == "38273328":
        # Use the paragraph text directly for this article, including inline text
        # and excluding tables. Validate each selected span against the XML below.
        body = "\n\n".join(words(p) for p in doc.xpath(
            "./body//p[not(ancestor::p) and not(ancestor::table-wrap)]"
        ))
        selected = passages(body, SOURCES[pmid][2])
        if not all(s.encode("utf-8") in raw for s in selected.split("\n\n[…]\n\n")):
            raise ValueError("Recheck the raw XML passages")
    else:
        body = XMLExtractor().extract(raw)
    if not (title and authors and year and journal and body and len(body) > 10000):
        raise ValueError("Incomplete article")
    header = [title, ", ".join(authors), f"{journal} ({year})", f"https://doi.org/{doi}", license_url,
              f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML",
              "Article body extracted from JATS. Layout, front matter and back matter omitted."]
    text = "\n".join(header) + "\n\n" + body + "\n"
    # The first article names an imaging program with an embedded at sign.
    if "@" in text.replace("Look@NanoSIMS", ""):
        raise ValueError("Check for contact information")
    source = ReferenceContent(reference_id=f"PMID:{pmid}", title=title, authors=authors, year=year,
                              journal=journal, doi=doi, content=body, content_type="full_text")
    return source, text


def passages(body, positions):
    parts = [body[a:b] for a, b in positions]
    if (not parts or any(not (0 <= a < b <= len(body)) for a, b in positions)
            or any(s != s.strip() or not s or "\n" in s for s in parts)
            or len(" ".join(parts).split()) > 25):
        raise ValueError("Check selected passages")
    return "\n\n[…]\n\n".join(parts)


def save(folder, item):
    folder.mkdir(mode=0o700)
    writer = ReferenceFetcher(ReferenceValidationConfig(cache_dir=folder.resolve()))
    writer._save_to_disk(item)
    saved = writer._load_from_disk(item.reference_id)
    if not saved or saved.content != item.content or saved.title != item.title or saved.doi != item.doi:
        raise ValueError("Check saved article")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("pmid", choices=SOURCES)
    parser.add_argument("--find", help="Inspect matches with zero-based character positions privately")
    parser.add_argument("--out", type=Path, help="New directory inside .temp only")
    args = parser.parse_args()
    item, text = read_source(args.root, args.pmid)
    print(item.reference_id, item.doi, item.year, item.title, len(item.content))
    if args.find:
        for match in re.finditer(args.find, item.content, re.I):
            print(match.span(), match.group())
        return
    short = passages(item.content, SOURCES[args.pmid][2])
    print(short)
    if args.out:
        if not args.out.resolve().is_relative_to(Path(".temp").resolve()):
            raise ValueError("Keep staging private")
        args.out.mkdir(mode=0o700)
        save(args.out / "full", item)
        (args.out / "article.txt").write_text(text, encoding="utf-8")
        item.content, item.content_type = short, "excerpt"
        save(args.out / "excerpt", item)


if __name__ == "__main__":
    main()
