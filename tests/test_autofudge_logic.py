from __future__ import annotations

from typing import Any

from audiofudge import autofudge


def test_get_eligible_algorithms_excludes_known_blocklist(monkeypatch):
    fake_algorithms: dict[str, Any] = {
        "autofudge": {"params": []},
        "fracture": {"params": []},
        "sox_noiseprof": {"params": []},
        "ok_algo": {"params": []},
    }
    monkeypatch.setattr(autofudge, "ALGORITHMS", fake_algorithms)

    eligible = autofudge.get_eligible_algorithms()

    assert "autofudge" not in eligible
    assert "fracture" not in eligible
    assert "sox_noiseprof" not in eligible
    assert "ok_algo" in eligible


def test_get_eligible_algorithms_excludes_required_secondary_file_params(monkeypatch):
    fake_algorithms = {
        "needs_filter": {"params": [{"name": "filter_file", "type": "file"}]},
        "needs_target": {"params": [{"name": "target_file", "type": "file"}]},
        "needs_modulator": {"params": [{"name": "modulator_file", "type": "file"}]},
        "safe": {"params": [{"name": "mix", "type": "float"}]},
    }
    monkeypatch.setattr(autofudge, "ALGORITHMS", fake_algorithms)

    eligible = autofudge.get_eligible_algorithms()

    assert "needs_filter" not in eligible
    assert "needs_target" not in eligible
    assert "needs_modulator" not in eligible
    assert "safe" in eligible


def test_get_eligible_algorithms_keeps_irrelevant_file_params(monkeypatch):
    fake_algorithms = {
        "custom_file": {"params": [{"name": "impulse", "type": "file"}]},
    }
    monkeypatch.setattr(autofudge, "ALGORITHMS", fake_algorithms)

    eligible = autofudge.get_eligible_algorithms()

    assert "custom_file" in eligible
