"""GapMech #22, 2026-12-28. Import or check public explorer files from a local hub commit.

Inputs: X-Mech clone and full commit. Output: vendor/xmech, only with --write.
Run from the GapMech root with PYTHONPATH=src. No network or working tree inputs.
"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from gapmech.explorer import FILES, SOURCE, shards, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hub", type=Path)
    parser.add_argument("revision")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}", args.revision):
        parser.error("Supply a full hub commit")

    def read(name):
        return subprocess.check_output(["git", "-C", args.hub, "show", f"{args.revision}:{name}"])

    files = {name: read(name) for name in FILES}
    manifest = json.loads(files["assets/gaps/manifest.json"])
    data = {name: verify(read("assets/gaps/" + name), digest, name)
            for name, digest in shards(manifest).items()}
    pin = {"repository": "CultureBotAI/CultureBotAI.github.io", "revision": args.revision,
           "sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in files.items()}}
    files["pin.json"] = (json.dumps(pin, sort_keys=True, indent=2) + "\n").encode()
    if args.write:
        for name, raw in files.items():
            path = SOURCE / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        with ZipFile(SOURCE / "data.zip", "w") as bundle:
            for name in sorted(data):
                bundle.writestr(ZipInfo(name), data[name], compress_type=ZIP_DEFLATED)
    if args.check or args.write:
        for name, raw in files.items():
            if (SOURCE / name).read_bytes() != raw:
                raise ValueError(f"Source differs from hub at {name}")
        with ZipFile(SOURCE / "data.zip") as bundle:
            if sorted(bundle.namelist()) != sorted(data) or any(
                bundle.read(name) != raw for name, raw in data.items()
            ):
                raise ValueError("Data differs from the pinned hub commit")
    print("Verified" if args.write or args.check else "Dry run", args.revision,
          len(data), "data files", manifest["counts"])


if __name__ == "__main__":
    main()
