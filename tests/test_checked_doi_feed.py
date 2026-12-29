"""Exercise roster drift and manual receipt checks without a network or private data."""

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
