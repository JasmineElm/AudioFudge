"""Behavioral tests for CLI execution and wiring."""

import os
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from audiofudge import cli as cli_module

RUN_DSP = getattr(cli_module, "_run_dsp")


def test_run_dsp_success_emits_success():
    func = Mock()

    RUN_DSP("demo", func, in_path="in.wav", out_path="out.wav")

    func.assert_called_once_with(in_path="in.wav", out_path="out.wav")


@pytest.mark.parametrize(
    "exc", [ValueError("bad"), RuntimeError("bad"), OSError("bad")]
)
def test_run_dsp_known_exceptions_exit_one(exc):
    func = Mock(side_effect=exc)

    with pytest.raises(SystemExit) as raised:
        RUN_DSP("demo", func, in_path="in.wav", out_path="out.wav")

    assert raised.value.code == 1


def test_run_dsp_unknown_exception_is_not_swallowed():
    func = Mock(side_effect=TypeError("bad"))

    with pytest.raises(TypeError):
        RUN_DSP("demo", func, in_path="in.wav", out_path="out.wav")


def test_run_dsp_verbose_emits_missing_input(monkeypatch, capsys):
    monkeypatch.setenv("AUDIOFUDGE_VERBOSE", "1")
    monkeypatch.setattr(cli_module.os.path, "exists", lambda _: False)

    RUN_DSP("demo", lambda **_: None, in_path="missing.wav", out_path="out.wav")
    captured = capsys.readouterr()

    assert "[Validation] Input file missing: missing.wav" in captured.err


def test_run_dsp_verbose_emits_output_created(monkeypatch, capsys):
    monkeypatch.setenv("AUDIOFUDGE_VERBOSE", "1")

    def fake_exists(path):
        return path in {"in.wav", "out.wav"}

    monkeypatch.setattr(cli_module.os.path, "exists", fake_exists)

    RUN_DSP("demo", lambda **_: None, in_path="in.wav", out_path="out.wav")
    captured = capsys.readouterr()

    assert "[Validation] Input file loaded: in.wav" in captured.out
    assert "[Validation] Output file created: out.wav" in captured.out


def test_cli_root_invokes_tui(monkeypatch):
    runner = CliRunner()
    called = {"count": 0}

    def fake_run_tui():
        called["count"] += 1

    import audiofudge.tui as tui_module

    monkeypatch.setattr(tui_module, "run_tui", fake_run_tui)

    result = runner.invoke(cli_module.cli, [])
    assert result.exit_code == 0
    assert called["count"] == 1


def test_cli_verbose_sets_env_and_invokes_tui(monkeypatch):
    runner = CliRunner()
    called = {"count": 0}

    def fake_run_tui():
        called["count"] += 1

    import audiofudge.tui as tui_module

    monkeypatch.setattr(tui_module, "run_tui", fake_run_tui)
    monkeypatch.delenv("AUDIOFUDGE_VERBOSE", raising=False)

    result = runner.invoke(cli_module.cli, ["--verbose"])

    assert result.exit_code == 0
    assert called["count"] == 1
    assert os.environ.get("AUDIOFUDGE_VERBOSE") == "1"


def test_pvoc_forwards_parsed_options_to_run_dsp(monkeypatch, tmp_path):
    runner = CliRunner()
    in_path = tmp_path / "input.wav"
    in_path.touch()
    out_path = tmp_path / "output.wav"

    mocked_run = Mock()
    monkeypatch.setattr(cli_module, "_run_dsp", mocked_run)

    result = runner.invoke(
        cli_module.cli,
        [
            "pvoc",
            str(in_path),
            str(out_path),
            "--stretch",
            "2.5",
            "--shift",
            "3",
            "--window-type",
            "hamming",
            "--fft-size",
            "2048",
            "--overlap",
            "8",
            "--phase-locking",
            "--gate-thresh",
            "-70",
            "--gate-ratio",
            "0.4",
        ],
    )

    assert result.exit_code == 0
    mocked_run.assert_called_once()
    args, kwargs = mocked_run.call_args
    assert args[0] == "Phase Vocoder processing"
    assert args[1] is cli_module.dsp.phase_vocoder
    assert kwargs["in_path"] == str(in_path)
    assert kwargs["out_path"] == str(out_path)
    assert kwargs["stretch"] == 2.5
    assert kwargs["shift"] == "3"
    assert kwargs["fft_size"] == 2048
    assert kwargs["overlap"] == 8
    assert kwargs["phase_locking"] is True
    assert kwargs["gate_thresh_db"] == -70.0
    assert kwargs["gate_ratio"] == 0.4
