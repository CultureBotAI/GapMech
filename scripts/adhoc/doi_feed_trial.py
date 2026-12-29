"""Daily DOI feed, 2026-12-28. Prepare and qualify the reviewed roster for scheduling.

Inputs are the trusted runtime, existing launchd definition and a new private
trial directory. The candidate runs the pinned scheduled entry point against
the same stores under the source lock. Its receipts stay separate. Never
install a plist, change a live marker, or load or unload a job.
"""

import argparse
import fcntl
import json
import os
import plistlib
import stat
import subprocess
import sys
from pathlib import Path

if __package__:
    from . import checked_doi_feed as reader
else:
    import checked_doi_feed as reader

HERE = Path(__file__).resolve()
FILES = (HERE.name, "checked_doi_feed.py")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def private(directory):
    info = directory.lstat()
    require(directory.is_dir() and directory.resolve() == directory and info.st_uid == os.getuid()
            and stat.S_IMODE(info.st_mode) == 0o700, "Expected a private owned directory")


def definition(original, trial):
    job = dict(original)
    program, flag, _, action = original["ProgramArguments"]
    require(flag == "-B" and action == "scheduled", "Unexpected launcher")
    job["ProgramArguments"] = [program, flag, str(trial / HERE.name), action]
    job["StandardOutPath"] = str(trial / "source.log")
    job["StandardErrorPath"] = str(trial / "source.err")
    return job


def hashes(directory):
    return {name: reader.digest((directory / name).read_bytes()) for name in FILES}


def prepare(feed, trial, member):
    private(feed.HERE)
    live = Path.home() / "Library/LaunchAgents" / (feed.LABEL + ".plist")
    original = plistlib.loads(live.read_bytes())
    expected = feed.plist()
    if original != expected:
        # A prior qualified release can be the active job. Do not modify
        # its files or inherit changes to other launch parameters.
        prior = Path(original["ProgramArguments"][2]).parent
        private(prior)
        require(original == definition(expected, prior)
                and live.read_bytes() == (prior / "candidate.plist").read_bytes()
                and hashes(prior) == json.loads((prior / "control.json").read_bytes())["source"],
                "Review changed launch parameters")
    require(member in feed.roster(), "Canary must be in the reviewed roster")
    require(trial.parent.resolve() == trial.parent and trial != feed.HERE, "Invalid trial path")
    trial.mkdir(mode=0o700)
    private(trial)
    for name in FILES:
        with (trial / name).open("xb") as output:
            output.write((HERE.parent / name).read_bytes())
        (trial / name).chmod(0o400)
    with (trial / "candidate.plist").open("xb") as output:
        plistlib.dump(definition(original, trial), output)
    reader.save(trial / "control.json", {"source": hashes(HERE.parent), "member": member})
    return inspect(feed, trial)


def inspect(feed, trial):
    private(trial)
    control = json.loads((trial / "control.json").read_bytes())
    job = plistlib.loads((trial / "candidate.plist").read_bytes())
    require(job == definition(feed.plist(), trial), "Unexpected candidate launch parameters")
    require(hashes(HERE.parent) == control["source"] == hashes(trial), "Candidate source changed")
    require(control["member"] in feed.roster(), "Unreviewed canary")
    return job, control


def execute(job):
    """Replay the candidate arguments, directory, nice level and inherited agent."""
    agent = subprocess.check_output(["/bin/launchctl", "getenv", "SSH_AUTH_SOCK"], text=True).strip()
    require(agent and Path(agent).is_socket(), "Missing launchd authentication agent")
    env = dict(job["EnvironmentVariables"], HOME=str(Path.home()), SSH_AUTH_SOCK=agent)
    with open(job["StandardOutPath"], "ab") as out, open(job["StandardErrorPath"], "ab") as err:
        subprocess.run(
            ["/usr/bin/nice", "-n", str(job["Nice"]), *job["ProgramArguments"]],
            cwd=job["WorkingDirectory"], env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
            umask=job["Umask"], check=True,
        )


def qualify(feed, policy, trial, member):
    proof = json.loads((trial / "canary.json").read_bytes())
    require(proof["policy"] == policy and not proof["plan"] and proof["verified"] == 1
            and set(proof["pins"]) == {member}, "Invalid candidate canary")
    require(proof["pins"] == feed.remote_sources("status", member)
            and proof["pins"] == feed.refresh(True, member)["pins"], "Canary pin changed")
    require(not (trial / "enabled").exists(), "Candidate already qualified")
    reader.save(trial / "enabled", proof)
    return proof


def scheduled(feed, policy, trial, control):
    """Use the original scheduled code including its atomic receipt and readback."""
    marker = trial / "enabled"
    member = control["member"]
    if marker.exists():
        prior = json.loads(marker.read_bytes())
        require(prior == json.loads((trial / "canary.json").read_bytes())
                and prior["verified"] == 1 and not prior["plan"] and set(prior["pins"]) == {member}
                and prior["policy"]["reader"] == policy["reader"], "Invalid qualification")
        if not (trial / "latest.json").exists():
            require(prior["policy"] == policy and prior["pins"] == feed.remote_sources("status", member)
                    and prior["pins"] == feed.refresh(True, member)["pins"], "Requalify changed input")
    refresh = feed.refresh

    def checked(plan, selected):
        require(not plan and (selected is None) == marker.exists(), "Inconsistent scheduled mode")
        key = None if selected is None else member
        result = refresh(False, key)
        expected = set(feed.roster()) if key is None else {key}
        require(not result["plan"] and set(result["pins"]) == expected
                and result["verified"] == len(expected), "Incomplete scheduled receipt")
        return dict(result, policy=policy)

    # The caller holds the existing source lock. Only this child redirects
    # the original scheduler's state files and chooses a changed canary.
    feed.HERE = trial
    feed.refresh = checked
    feed.main()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "manual", "qualify", "scheduled"))
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--trial", type=Path)
    parser.add_argument("--member")
    args = parser.parse_args()
    child = args.action == "scheduled"
    if child:
        require(sys.argv[1:] == ["scheduled"], "Unexpected launch arguments")
        runtime, trial = Path(os.environ["PYTHONPATH"]).parent, HERE.parent
    else:
        if not args.runtime or not args.trial or (args.action == "prepare") != bool(args.member):
            parser.error("Specify runtime and trial. Only preparation requires a member.")
        runtime, trial = args.runtime.resolve(), args.trial.absolute()
    feed, policy = reader.load_feed(runtime)
    if args.action == "prepare":
        job, control = prepare(feed, trial, args.member)
        print(json.dumps(control, sort_keys=True))
        return
    job, control = inspect(feed, trial)
    if args.action == "manual":
        execute(job)
        return
    with (feed.HERE / "source.lock").open("r") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if child:
            require(Path.cwd() == feed.HERE, "Unexpected working directory")
            scheduled(feed, policy, trial, control)
        else:
            print(json.dumps(qualify(feed, policy, trial, control["member"]), sort_keys=True))


if __name__ == "__main__":
    main()
