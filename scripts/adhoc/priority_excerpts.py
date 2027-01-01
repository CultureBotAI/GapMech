"""2027-01-01 GapMech priorities. Export reviewed passages from eight original
validator lookups into a NEW directory via the locked validator's cache writer.
Inputs are private source snapshots. Never read a proposed record to make
its own evidence. Byte offsets refer to the original Markdown, end exclusive.
"""
import argparse
import hashlib
from pathlib import Path

from linkml_reference_validator.cache import cache_filename
from linkml_reference_validator.etl.reference_fetcher import ReferenceFetcher
from linkml_reference_validator.models import ReferenceContent, ReferenceValidationConfig

SOURCES = {
    "PMID:42513902": ("d07d3d29b74069d0b7643addf07e4d4f84d9e9c9b830381f0bd482b7e5e4cef5",
                      [(12950, 13005), (42440, 42468), (42542, 42561)]),
    "PMID:42218210": ("720cbec6d13008933cf9fa0c550cd6e6905fa012081f99e203cc5a898c93cdb4",
                      [(14939, 15006)]),
    "PMID:38063415": ("1d9e883c04518e59517ed0ef3324e7bb951b4f039d1f0c462d7cc0343e44433b",
                      [(1834, 1912), (19719, 19785)]),
    "PMID:38628812": ("3625c5a754d5452fdfeb7036e8b0900c6ce4fe6df8f3583fa6a1c5378e9143bb",
                      [(1355, 1496)]),
    "PMID:34050180": ("a803a3c69c5c73301112cbd2bbe52b75e6d704393be12a1f72aaa1e36b1baa21",
                      [(1990, 2088)]),
    "PMID:32298230": ("e5d1044489a6a6a6fb8b7eb60bf8e6e7b950e2c097d4abf4686bfb449077f5ef",
                      [(1162, 1251)]),
    "DOI:10.1088/1361-6463/aa87df": ("f88c1c59cfe8aecd87b33baf02892cf10941088e2e8beeed031b24241f55493e",
                                    [(1938, 2017)]),
    "PMID:31081214": ("17d5ce1a0627278462f49a7f237959fa534a39164c7dc3319ce041d6926b569f",
                      [(15659, 15694), (15827, 15891)]),
}


def extract(root, ref):
    expected, spans = SOURCES[ref]
    raw = (root / cache_filename(ref)).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Recheck changed source and offsets for {ref}")
    reader = ReferenceFetcher(ReferenceValidationConfig(cache_dir=root))
    source = reader._load_from_disk(ref)
    if not source or source.reference_id != ref or not source.title or not source.content:
        raise ValueError(f"Missing source identity or text for {ref}")
    parts = [raw[start:end].decode("utf-8") for start, end in spans]
    if not all(part.strip() and part in source.content for part in parts):
        raise ValueError(f"Passage outside source body for {ref}")
    content = "\n\n[…]\n\n".join(parts)
    if len(" ".join(parts).split()) > 25 or "@" in content:
        raise ValueError("Check excerpt length or contact details")
    return ReferenceContent(reference_id=ref, content=content, content_type="excerpt",
                            title=source.title, journal=source.journal,
                            authors=source.authors, year=source.year, doi=source.doi)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=Path)
    parser.add_argument("--only", choices=SOURCES)
    parser.add_argument("--output", type=Path, help="Omit for a dry run")
    args = parser.parse_args()
    items = [extract(args.originals.resolve(), ref) for ref in ([args.only] if args.only else SOURCES)]
    for item in items:
        print(item.reference_id, item.content.replace("\n", " "))
    if not args.output:
        return
    args.output.mkdir(mode=0o700)
    writer = ReferenceFetcher(ReferenceValidationConfig(cache_dir=args.output.resolve()))
    for item in items:
        writer._save_to_disk(item)
        copy = writer._load_from_disk(item.reference_id)
        if not copy or copy.content != item.content or copy.title != item.title:
            raise ValueError(f"Check round trip for {item.reference_id}")


if __name__ == "__main__":
    main()
