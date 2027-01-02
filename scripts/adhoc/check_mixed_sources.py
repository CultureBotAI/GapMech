"""2027-01-01 GapMech #52 follow-up. Read a DOI list from the evidence review.
Use the installed library client for one PDF at a time and retain private JSON
receipts. No acquisition, ingestion, configuration changes or publication.
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

CLIENT = Path.home() / ".local/bin/literature"


def lookup(doi, folder):
    dest = folder / (hashlib.sha256(doi.encode()).hexdigest() + ".json")
    if dest.exists():
        result = json.loads(dest.read_text())
        if result["doi"] != doi:
            raise ValueError("Unexpected receipt")
    else:
        command = [str(CLIENT), "get", "--id", "doi:" + doi, "--kind", "pdf"]
        proc = subprocess.run(command, capture_output=True, timeout=180)
        result = json.loads(proc.stdout or proc.stderr)
        result["doi"] = doi
        if (proc.returncode, result["status"]) not in {(0, "ok"), (1, "missing")}:
            raise ValueError(f"Review lookup for {doi}: {result['status']}")
    if result["status"] == "ok":
        with Path(result["local_path"]).open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != result["object_sha256"]:
                raise ValueError("Object digest mismatch")
    else:
        heads = result.get("verified_snapshot")
        if (result["status"] != "missing" or not isinstance(heads, dict) or not heads
                or not all(node.strip() and isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest)
                           for node, digest in heads.items())):
            raise ValueError("Unverified catalog result")
    if not dest.exists():
        with dest.open("x") as output:
            json.dump(result, output, sort_keys=True)
    print(doi, result["status"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("--only")
    parser.add_argument("--out", type=Path, help="Private receipt directory. Omit to plan.")
    args = parser.parse_args()
    with args.sources.open(encoding="utf-8") as stream:
        ids = [r["doi"] for r in csv.DictReader(stream, delimiter="\t")]
    if not ids or len(set(ids)) != len(ids) or not all(re.fullmatch(r"10\.\d{4,9}/[\w./-]+", d) for d in ids):
        raise ValueError("Expected distinct DOI identifiers")
    if args.only:
        if args.only not in ids:
            parser.error("Select a listed DOI")
        ids = [args.only]
    print("PDF lookups", len(ids), flush=True)
    if args.out:
        folder = args.out.resolve()
        if not folder.is_relative_to(Path(".temp").resolve()):
            raise ValueError("Keep receipts in the private worktree directory")
        folder.mkdir(mode=0o700, exist_ok=True)
        for doi in ids:
            lookup(doi, folder)


if __name__ == "__main__":
    main()
