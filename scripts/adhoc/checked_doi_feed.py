"""GapMech DOI roster repair, 2026-12-28.

Read the private December 26 feed runtime and cached CLAW Git revisions.
Plan by default. An explicit manual transfer stages only the original sources
in the owner's M5 stores and saves a separate private, read-back receipt.
The same reader serves as an isolated source receiver (issue 35, 2026-12-29).
"""

import argparse
import fcntl
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

BASE = "1cf926eb16d70bfc81e120eb622b16063c4511e9c3d9cb534765a1f67621a91f"
HELD = ("rnatraitsmech", "gapmech", "scaleupmech")
# SHA-256 of fleet.yaml at 5669421d, 67d47940, 30da1568, 68bf457d respectively.
REVIEWED = {
    BASE: (),
    "9bcedc57ec89b5dc037c97f8225eb7b066f6fea35237ea063851af47d41f04fd": HELD[:1],
    "a08db7a02c265f9bb0238f96245c69fa28b7a5187b9ea21c3f27a9ce6c6abcca": HELD[:2],
    "3ec6a584623b67c4f7944bd36dc4033c3b00b59717e61da2cc9e928f3a8838ca": HELD,
}
RUNTIME = {
    "doi_fleet_sources.py": "7c60318cfa70dec80cf075808d7d3aa924361a03532ec794781085cfcd04fc96",
    "doi_fleet_feed.py": "6a1a0ac16ed721d83e81566d72882db995aba0c4e8352a53c8c3aca03d468cce",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def reviewed(base, current):
    import yaml

    if digest(base) != BASE or digest(current) not in REVIEWED:
        raise ValueError("Unreviewed CLAW manifest. Review changes before transferring sources.")
    held = REVIEWED[digest(current)]
    old = yaml.safe_load(base)
    new = yaml.safe_load(current)
    for key in held:
        extra = new["mechs"].pop(key)
        if extra["capabilities"]["knowledge_gap_scan"]["status"] != "disabled":
            raise ValueError("Review new member capabilities")
    if new != old or len(old["mechs"]) != 17:
        raise ValueError("The 17 reviewed sources or registry metadata changed")
    return held


def checked_roster(sources):
    """Independently validate the local registry on each end of a transfer."""
    repo = sources.REGISTRY
    tip = sources.local_tip(repo, sources.CLAW)
    pin = sources.revision(repo, sources.CLAW, sources.FLEET_REV)
    if not sources.ancestor(repo, pin, tip):
        raise ValueError("Registry is behind or diverged from the original baseline")
    base = sources.git(repo, "show", pin + ":" + sources.MANIFEST)
    current = sources.git(repo, "show", tip + ":" + sources.MANIFEST)
    held = reviewed(base, current)
    # Keep the original archive reader's digest, size and directory checks.
    data = sources.roster(archive=repo)

    def roster():
        if sources.local_tip(repo, sources.CLAW) != tip:
            raise ValueError("CLAW changed during preflight. Replan.")
        return data

    return roster, {
        "registry": tip, "manifest": digest(current), "held": list(held),
        "reader": digest(Path(__file__).read_bytes()),
    }


def receiver_root(state):
    return state.parent / ("doi-feed-receiver-" + digest(Path(__file__).read_bytes()))


def route(feed, sources):
    # Both private modules build remote commands. Their STORES references
    # must still point to the original destination, including ancestry checks.
    feed.roster, policy = checked_roster(sources)
    if feed.STATE != sources.STATE or feed.STORES != sources.STORES:
        raise ValueError("Inconsistent feed roots")
    feed.STATE = sources.STATE = receiver_root(sources.STATE)
    return feed, policy


def load_feed(root):
    # This is a trusted checkout of the private runtime, including its existing dependencies.
    scripts = root / "scripts/adhoc"
    for name, expected in RUNTIME.items():
        if digest((scripts / name).read_bytes()) != expected:
            raise ValueError(f"Review changed feed code in {name}")
    sys.path[:0] = [str(scripts), str(root / "src")]
    import doi_fleet_feed as feed
    import doi_fleet_sources as sources

    return route(feed, sources)


def receive():
    """Run the pinned receiver CLI without modifying the inventory's hashed code tree."""
    if sys.argv[1:2] not in (["status"], ["seed"], ["receive"]):
        raise ValueError("Unsupported receiver operation")
    state = Path.home() / "agent-work/GapMech/doi-harvest"
    filename = "doi_fleet_sources.py"
    expected = receiver_root(state) / "scripts/adhoc" / filename
    if expected != Path(__file__).resolve():
        raise ValueError("Unexpected receiver location or digest")
    native = state / "scripts/adhoc" / filename
    if digest(native.read_bytes()) != RUNTIME[filename]:
        raise ValueError("Review changed receiver runtime")
    sys.path[:0] = [str(native.parent), str(state / "src")]
    import doi_fleet_sources as sources

    if Path(sources.__file__).resolve() != native or state != sources.STATE:
        raise ValueError("Unexpected receiver runtime")
    sources.roster, _ = checked_roster(sources)
    sources.main()


def save(path, record):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as out:
        json.dump(record, out, sort_keys=True)
    os.replace(out.name, path)
    if json.loads(path.read_bytes()) != record:
        raise ValueError("Receipt readback failed")


def run(feed, policy, directory, action, member):
    canary = directory / "canary.json"
    if action == "fleet":
        prior = json.loads(canary.read_bytes())
        if (prior["policy"] != policy or prior["plan"] or prior["verified"] != 1
                or len(prior["pins"]) != 1 or not prior["pins"].keys() <= feed.roster().keys()):
            raise ValueError("Run a canary with this roster first")
        key = next(iter(prior["pins"]))
        if (prior["pins"] != feed.remote_sources("status", key)
                or prior["pins"] != feed.refresh(True, key)["pins"]):
            raise ValueError("Canary pin changed. Replan and rerun canary.")
    result = feed.refresh(action == "plan", member)
    expected = {member} if member else set(feed.roster())
    if set(result["pins"]) != expected or result["verified"] != len(expected):
        raise ValueError("Incomplete source receipt")
    result["policy"] = policy
    if action != "plan":
        save(directory / (action + ".json"), result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True, help="Trusted private phase-7 checkout")
    parser.add_argument("action", choices=("plan", "canary", "fleet"), nargs="?", default="plan")
    parser.add_argument("--member", help="One source for plan or canary")
    args = parser.parse_args()
    if (args.action == "canary" and not args.member) or (args.action == "fleet" and args.member):
        parser.error("canary requires --member and fleet takes none")
    os.umask(0o077)
    feed, policy = load_feed(args.runtime.resolve())
    if args.member and args.member not in feed.roster():
        parser.error("Unknown or held member")
    directory = Path(".temp/doi-feed-recovery")
    with (feed.HERE / "source.lock").open("r") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = run(feed, policy, directory, args.action, args.member)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    if Path(__file__).name == "doi_fleet_sources.py":
        receive()
    else:
        main()
