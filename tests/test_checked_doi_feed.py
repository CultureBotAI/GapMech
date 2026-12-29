"""Exercise roster drift and manual receipt checks without a network or private data."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from scripts.adhoc import checked_doi_feed as feed


def test_roster(monkeypatch):
    members = {str(i): {"name": i} for i in range(17)}
    base = yaml.safe_dump({"mechs": members}).encode()
    monkeypatch.setattr(feed, "BASE", feed.digest(base))
    with pytest.raises(ValueError, match="Unreviewed"):
        feed.reviewed(base, base)
    members["extra"] = {"capabilities": {"knowledge_gap_scan": {"status": "disabled"}}}
    current = yaml.safe_dump({"mechs": members}).encode()
    monkeypatch.setitem(feed.REVIEWED, feed.digest(current), ("extra",))
    assert feed.reviewed(base, current) == ("extra",)
    members["2"]["name"] = "changed"
    drift = yaml.safe_dump({"mechs": members}).encode()
    monkeypatch.setitem(feed.REVIEWED, feed.digest(drift), ("extra",))
    with pytest.raises(ValueError, match="metadata changed"):
        feed.reviewed(base, drift)
    with pytest.raises(ValueError, match="Unreviewed"):
        feed.reviewed(drift, current)


def test_canary_before_fleet(tmp_path):
    pins = {"a": "a" * 40, "b": "b" * 40}

    def refresh(plan, member):
        chosen = {member: pins[member]} if member else dict(pins)
        return {"plan": plan, "pins": chosen, "verified": len(chosen)}

    runtime = SimpleNamespace(roster=lambda: pins, refresh=refresh,
                              remote_sources=lambda _, key: {key: pins[key]})
    policy = {"registry": "tested"}
    assert feed.run(runtime, policy, tmp_path, "plan", None)["plan"]
    assert not list(tmp_path.iterdir())
    with pytest.raises(FileNotFoundError):
        feed.run(runtime, policy, tmp_path, "fleet", None)
    feed.run(runtime, policy, tmp_path, "canary", "a")
    with pytest.raises(ValueError, match="canary"):
        feed.run(runtime, {}, tmp_path, "fleet", None)
    assert feed.run(runtime, policy, tmp_path, "fleet", None)["pins"] == pins
    pins["a"] = "c" * 40
    with pytest.raises(ValueError, match="pin changed"):
        feed.run(runtime, policy, tmp_path, "fleet", None)
    runtime.remote_sources = lambda _, key: {key: "a" * 40}
    with pytest.raises(ValueError, match="pin changed"):
        feed.run(runtime, policy, tmp_path, "fleet", None)


def registry(tmp_path, monkeypatch):
    members = {str(i): {"name": i} for i in range(17)}
    base = yaml.safe_dump({"mechs": members}).encode()
    members["held"] = {"capabilities": {"knowledge_gap_scan": {"status": "disabled"}}}
    current = yaml.safe_dump({"mechs": members}).encode()
    monkeypatch.setattr(feed, "BASE", feed.digest(base))
    monkeypatch.setattr(feed, "REVIEWED", {feed.digest(current): ("held",)})
    state = tmp_path / "agent-work/GapMech/doi-harvest"
    return SimpleNamespace(
        REGISTRY=tmp_path, CLAW="example", FLEET_REV="base", MANIFEST="fleet.yaml",
        STATE=state, STORES=state / "sources",
        ancestor=lambda *_: True, local_tip=lambda *_: "tip", revision=lambda *_: "base",
        git=lambda _, cmd, ref: base if ref.startswith("base:") else current,
        roster=lambda archive: yaml.safe_load(base)["mechs"],
    )


def test_both_remote_command_paths_keep_original_stores(tmp_path, monkeypatch):
    runtime = registry(tmp_path, monkeypatch)
    driver = SimpleNamespace(STATE=runtime.STATE, STORES=runtime.STORES)
    dest, stores = feed.receiver_root(runtime.STATE), runtime.STORES
    driver, policy = feed.route(driver, runtime)
    assert driver.STATE == runtime.STATE == dest
    assert driver.STORES == runtime.STORES == stores
    assert policy["held"] == ["held"] and len(driver.roster()) == 17
    runtime.local_tip = lambda *_: "changed"
    with pytest.raises(ValueError, match="CLAW changed"):
        driver.roster()


def test_receiver_rechecks_registry_and_runtime(tmp_path, monkeypatch):
    runtime = registry(tmp_path, monkeypatch)
    monkeypatch.setenv("HOME", str(tmp_path))
    home = runtime.STATE / "scripts/adhoc"
    home.mkdir(parents=True)
    native = home / "doi_fleet_sources.py"
    native.write_bytes(b"synthetic runtime")
    monkeypatch.setitem(feed.RUNTIME, native.name, feed.digest(native.read_bytes()))
    calls = []
    runtime.__file__ = str(native)
    runtime.main = lambda: calls.append(runtime.roster())
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.setitem(sys.modules, "doi_fleet_sources", runtime)
    dest = feed.receiver_root(runtime.STATE) / "scripts/adhoc" / native.name
    dest.parent.mkdir(parents=True)
    dest.write_bytes(Path(feed.__file__).read_bytes())
    monkeypatch.setattr(feed, "__file__", str(dest))
    monkeypatch.setattr(sys, "argv", [str(dest), "status"])
    feed.receive()
    assert len(calls) == 1 and len(calls[0]) == 17 and "held" not in calls[0]
    runtime.git = lambda *_: b"unreviewed"
    with pytest.raises(ValueError, match="Unreviewed"):
        feed.receive()
    native.write_bytes(b"changed native")
    with pytest.raises(ValueError, match="changed receiver"):
        feed.receive()
    dest.write_bytes(b"changed wrapper")
    with pytest.raises(ValueError, match="location or digest"):
        feed.receive()
    monkeypatch.setattr(sys, "argv", [str(dest), "peer"])
    with pytest.raises(ValueError, match="Unsupported"):
        feed.receive()
    assert len(calls) == 1
