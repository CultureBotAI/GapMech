"""GapMech DOI roster review, 2026-12-28. Compare offline fleet.yaml files and print exclusions."""

import argparse
from pathlib import Path

from checked_doi_feed import digest, reviewed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidates", type=Path, nargs="+")
    args = parser.parse_args()
    base = args.baseline.read_bytes()
    for candidate in args.candidates:
        current = candidate.read_bytes()
        print(digest(current), "held", *reviewed(base, current))


if __name__ == "__main__":
    main()
