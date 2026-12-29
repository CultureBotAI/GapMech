"""Exercise the private daily DOI launch contract with synthetic source pins only."""

import json
import os
import plistlib
from types import SimpleNamespace

import pytest

from scripts.adhoc import doi_feed_trial as trial


def runtime(tmp_path):
    original = tmp_path / "live"
    original.mkdir(mode=0o700)
    pins = {"alpha": "a" * 40, "beta": "b" * 40}

    def refresh(plan, member):
        data = pins.copy() if member is None else {member: pins[member]}
        return dict(plan=plan, verified=len(data), pins=data, advances_from_m1=[])

    def scheduled():
        member = None if (feed.HERE / "enabled").exists() else "aimech"
        result = feed.refresh(False, member)
        trial.reader.save(feed.HERE / ("canary.json" if member else "latest.json"), result)

    feed = SimpleNamespace(HERE=original, refresh=refresh, roster=lambda: pins, main=scheduled,
                           remote_sources=lambda _, key: {key: pins[key]})
    return feed


def test_canary_and_same_scheduled_path(tmp_path):
    stage = tmp_path / "private"
    stage.mkdir(mode=0o700)
    feed = runtime(tmp_path)
    policy = {"reader": "test", "manifest": "v1"}
    control = {"member": "beta"}
    trial.scheduled(feed, policy, stage, control)
    assert not (stage / "enabled").exists()
    assert not (stage / "latest.json").exists()
    assert not list((tmp_path / "live").iterdir())
    assert json.loads((stage / "canary.json").read_bytes())["pins"] == {"beta": "b" * 40}

    feed = runtime_for_stage(tmp_path)
    trial.qualify(feed, policy, stage, "beta")
    feed.roster()["beta"] = "c" * 40
    with pytest.raises(ValueError, match="Requalify"):
        trial.scheduled(feed, policy, stage, control)
    assert not (stage / "latest.json").exists()
    feed.roster()["beta"] = "b" * 40
    trial.scheduled(feed, policy, stage, control)
    latest = json.loads((stage / "latest.json").read_bytes())
    assert latest["verified"] == 2
    assert latest["pins"] == feed.roster()


def runtime_for_stage(tmp_path):
    second = tmp_path / "second"
    second.mkdir()
    return runtime(second)


def test_partial_refresh_keeps_receipt(tmp_path):
    feed = runtime(tmp_path)
    feed.refresh = lambda *args: dict(plan=False, verified=0, pins={})
    prior = tmp_path / "canary.json"
    prior.write_bytes(b"previous")
    with pytest.raises(ValueError, match="Incomplete"):
        trial.scheduled(feed, {}, tmp_path, {"member": "alpha"})
    assert prior.read_bytes() == b"previous"


def test_replay_checks_definition_and_program(tmp_path, monkeypatch):
    feed = runtime(tmp_path)
    feed.LABEL = "example.feed"
    original = {
        "ProgramArguments": ["python", "-B", "old.py", "scheduled"],
        "WorkingDirectory": str(feed.HERE),
        "StartCalendarInterval": {"Hour": 3, "Minute": 35},
        "EnvironmentVariables": {"PATH": "/bin", "PYTHONPATH": "runtime/src"},
        "Umask": 0o077, "Nice": 10,
    }
    feed.plist = lambda: original
    monkeypatch.setenv("HOME", str(tmp_path))
    live = tmp_path / "Library/LaunchAgents/example.feed.plist"
    live.parent.mkdir(parents=True)
    raw = plistlib.dumps(original)
    live.write_bytes(raw)
    stage = tmp_path / "trial"
    job, _ = trial.prepare(feed, stage, "beta")
    assert live.read_bytes() == raw
    assert job["ProgramArguments"][-1] == "scheduled"
    assert job["EnvironmentVariables"] == original["EnvironmentVariables"]
    assert original["ProgramArguments"][2] == "old.py"
    captured = {}
    monkeypatch.setattr(trial.subprocess, "check_output", lambda *a, **kw: "/agent")
    monkeypatch.setattr(trial.Path, "is_socket", lambda _: True)
    monkeypatch.setattr(trial.subprocess, "run", lambda cmd, **kw: captured.update(cmd=cmd, **kw))
    trial.execute(job)
    assert captured["cmd"][3:] == job["ProgramArguments"]
    assert captured["cwd"] == str(feed.HERE)
    assert captured["env"]["SSH_AUTH_SOCK"] == "/agent"
    assert captured["umask"] == 0o077
    live.write_bytes((stage / "candidate.plist").read_bytes())
    following, _ = trial.prepare(feed, tmp_path / "following", "alpha")
    assert following["WorkingDirectory"] == job["WorkingDirectory"]
    assert live.read_bytes() == (stage / "candidate.plist").read_bytes()
    live.write_bytes(plistlib.dumps(dict(job, Nice=5)))
    with pytest.raises(ValueError, match="changed launch"):
        trial.prepare(feed, tmp_path / "unexpected", "alpha")
    job["ProgramArguments"][2] = "other.py"
    (stage / "candidate.plist").write_bytes(plistlib.dumps(job))
    with pytest.raises(ValueError, match="Unexpected candidate"):
        trial.inspect(feed, stage)
    (stage / "candidate.plist").write_bytes(plistlib.dumps(trial.definition(original, stage)))
    code = stage / trial.HERE.name
    os.chmod(code, 0o600)
    code.write_bytes(b"changed")
    with pytest.raises(ValueError, match="source changed"):
        trial.inspect(feed, stage)
