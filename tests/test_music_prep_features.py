"""Unit and CLI tests for analyze, tagging, extract, and batch processing."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from click.testing import CliRunner

from audiofudge import cli as cli_module
from audiofudge.batch import (
    BatchConfig,
    BatchNameGenerator,
    ChainStep,
    discover_audio_files,
    parse_chain_spec,
    run_batch,
)
from audiofudge.dsp_modules.analyze import (
    analyze_audio,
    detect_dual_mono,
    estimate_musical_key,
)
from audiofudge.dsp_modules.extract import (
    ExtractConfig,
    analyze_candidates,
    apply_loop_fade_array,
    extract_samples,
    trim_silence_bounds,
)
from audiofudge.dsp_modules.io import read_audio, write_audio
from audiofudge.dsp_modules.tagging import (
    build_metadata_from_file,
    tag_wav_file,
    write_wav_metadata,
)


def _make_sine_wav(
    path: Path, freq_hz: float = 440.0, duration_sec: float = 1.0, sr: int = 22050
) -> Path:
    """Create a mono sine wave WAV file for testing."""
    t = np.linspace(0.0, duration_sec, int(sr * duration_sec), endpoint=False)
    samples = (0.5 * np.sin(2.0 * np.pi * freq_hz * t)).astype(np.float32)[
        :, np.newaxis
    ]
    write_audio(str(path), samples, sr)
    return path


def _make_pulse_train_wav(
    path: Path, bpm: float = 120.0, duration_sec: float = 10.0, sr: int = 22050
) -> Path:
    """Create a periodic drum-like click train WAV file for BPM and extraction tests."""
    total = int(sr * duration_sec)
    audio = np.zeros(total, dtype=np.float32)
    step = int(round((60.0 / bpm) * sr))
    burst_len = int(0.03 * sr)
    t_burst = np.linspace(0.0, 0.03, burst_len, endpoint=False)
    burst = (
        0.8 * np.exp(-t_burst * 80.0) * np.sin(2.0 * np.pi * 220.0 * t_burst)
    ).astype(np.float32)
    for pos in range(0, total - burst_len, step):
        audio[pos : pos + burst_len] += burst
    write_audio(str(path), audio[:, np.newaxis], sr)
    return path


def test_analyze_audio_reports_levels_key_and_dual_mono(tmp_path: Path) -> None:
    wav_path = _make_sine_wav(tmp_path / "tone.wav", freq_hz=440.0, duration_sec=1.5)
    result = analyze_audio(wav_path)

    assert result.sample_rate == 22050
    assert result.channels == 1
    assert result.is_dual_mono is True
    assert result.duration_sec == pytest.approx(1.5, abs=0.05)
    assert result.peak_db == pytest.approx(-6.02, abs=0.5)
    assert result.musical_key is not None


def test_detect_dual_mono_distinguishes_true_stereo_and_dual_mono() -> None:
    t = np.linspace(0.0, 0.5, 4096, endpoint=False, dtype=np.float32)
    left = np.sin(2.0 * np.pi * 440.0 * t)
    right_diff = np.sin(2.0 * np.pi * 660.0 * t)
    assert detect_dual_mono(np.column_stack([left, left])) is True
    assert detect_dual_mono(np.column_stack([left, right_diff])) is False


def test_estimate_musical_key_returns_none_for_silence() -> None:
    silence = np.zeros(4096, dtype=np.float32)
    assert estimate_musical_key(silence, 22050) is None


def test_write_wav_metadata_embeds_id3_and_smpl_chunks(tmp_path: Path) -> None:
    wav_path = _make_sine_wav(tmp_path / "loop.wav", duration_sec=0.5)
    meta = build_metadata_from_file(
        wav_path,
        album="TestPack",
        source="minidisc",
        bpm=124.0,
        key="Am",
        dsp_chain="reverse",
    )
    write_wav_metadata(wav_path, meta, write_smpl=True)

    raw = wav_path.read_bytes()
    assert raw[:4] == b"RIFF"
    assert b"smpl" in raw
    assert b"id3 " in raw
    assert b"ID3\x04\x00\x00" in raw
    assert b"TestPack" in raw
    assert b"124" in raw
    assert b"Am" in raw
    assert b"reverse" in raw


def test_tag_wav_file_copies_and_tags_output(tmp_path: Path) -> None:
    src = _make_sine_wav(tmp_path / "src.wav", duration_sec=0.5)
    dst = tmp_path / "tagged.wav"
    tag_wav_file(str(src), str(dst), bpm=120.0, key="C", dsp_chain="pvoc")

    assert dst.exists()
    raw = dst.read_bytes()
    assert b"smpl" in raw
    assert b"pvoc" in raw


def test_trim_silence_bounds_and_loop_fade_array() -> None:
    sr = 10000
    samples = np.zeros(sr, dtype=np.float32)
    samples[2000:6000] = 0.5
    start_sec, end_sec = trim_silence_bounds(
        samples, sr, threshold_db=-30.0, preroll_ms=2.0
    )
    assert start_sec == pytest.approx(0.198, abs=0.005)
    assert end_sec == pytest.approx(0.602, abs=0.005)

    faded = apply_loop_fade_array(np.ones((200, 1), dtype=np.float32), sr, fade_ms=2.0)
    assert faded[0, 0] == pytest.approx(0.0)
    assert faded[-1, 0] == pytest.approx(0.0)


def test_extract_samples_finds_periodic_candidates_and_tags_wav(tmp_path: Path) -> None:
    src = _make_pulse_train_wav(tmp_path / "drums.wav", bpm=120.0, duration_sec=10.0)
    out = tmp_path / "out.wav"
    written = extract_samples(
        str(src),
        str(out),
        multi_sample=True,
        min_samples=2,
        max_samples=3,
        min_duration=1.0,
        max_duration=4.0,
    )

    assert len(written) >= 2
    for path in written:
        assert path.exists()
        data, sr = read_audio(str(path))
        assert sr == 22050
        assert data.shape[0] > 0
        assert b"id3 " in path.read_bytes()


def test_analyze_candidates_handles_short_file_as_passthrough() -> None:
    sr = 22050
    t = np.linspace(0.0, 1.0, sr, endpoint=False, dtype=np.float32)
    tone = 0.5 * np.sin(2.0 * np.pi * 440.0 * t)
    candidates = analyze_candidates(tone, sr, ExtractConfig(max_duration=4.0))
    assert len(candidates) == 1
    assert candidates[0].method in ("passthrough", "trimmed")


def test_parse_chain_spec_inline_and_json(tmp_path: Path) -> None:
    inline = parse_chain_spec("reverse,amplitude:gain_db=-3.5;normalize=false")
    assert inline == (
        ChainStep("reverse", {}),
        ChainStep("amplitude", {"gain_db": -3.5, "normalize": False}),
    )

    json_file = tmp_path / "chain.json"
    json_file.write_text(
        json.dumps(
            [{"algo": "reverse"}, {"algo": "amplitude", "params": {"gain_db": -2.0}}]
        ),
        encoding="utf-8",
    )
    loaded = parse_chain_spec(str(json_file))
    assert loaded == (
        ChainStep("reverse", {}),
        ChainStep("amplitude", {"gain_db": -2.0}),
    )


def test_discover_audio_files_skips_nested_output_dir(tmp_path: Path) -> None:
    in_dir = tmp_path / "inputs"
    out_dir = in_dir / "processed"
    in_dir.mkdir()
    out_dir.mkdir()
    a = _make_sine_wav(in_dir / "a.wav", duration_sec=0.2)
    _make_sine_wav(out_dir / "already_done.wav", duration_sec=0.2)

    found = discover_audio_files(in_dir, out_dir, recursive=True)
    assert found == [a.resolve()]


def test_batch_name_generator_supports_all_strategies(tmp_path: Path) -> None:
    src = tmp_path / "pack" / "kick.wav"
    for strategy in ("descriptive", "sequential", "source"):
        namer = BatchNameGenerator(
            BatchConfig(output_dir=tmp_path / "out", naming_strategy=strategy)
        )
        first = namer.next_output_path(src)
        second = namer.next_output_path(src)
        assert first != second
        assert first.suffix == ".wav"


def test_run_batch_predefined_chain_processes_and_tags_directory(
    tmp_path: Path,
) -> None:
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()
    _make_sine_wav(in_dir / "one.wav", duration_sec=0.3)
    _make_sine_wav(in_dir / "two.wav", duration_sec=0.3)

    cfg = BatchConfig(
        output_dir=out_dir,
        chain=parse_chain_spec("reverse,amplitude:gain_db=-3.0;normalize=false"),
        naming_strategy="sequential",
        workers=1,
        tag_outputs=True,
        write_smpl=True,
    )
    results = run_batch(in_dir, cfg)

    assert len(results) == 2
    assert all(r.status == "processed" for r in results)
    for res in results:
        assert res.chains_applied == ("reverse -> amplitude",)
        raw = res.output_paths[0].read_bytes()
        assert b"reverse -> amplitude" in raw
        assert b"smpl" in raw


def test_run_batch_random_mode_effects_each_candidate(
    tmp_path: Path, monkeypatch
) -> None:
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()
    _make_sine_wav(in_dir / "clip.wav", duration_sec=0.3)

    # Restrict eligible algorithms to fast deterministic reverse for a fast unit test.
    from audiofudge import batch as batch_module

    monkeypatch.setattr(
        batch_module,
        "get_eligible_algorithms",
        lambda _cats=None: {
            "reverse": {"title": "Reverse", "func": "reverse", "params": []}
        },
    )

    cfg = BatchConfig(
        output_dir=out_dir,
        random_mode=True,
        steps=1,
        seed=42,
        workers=1,
        tag_outputs=True,
    )
    results = run_batch(in_dir, cfg)

    assert len(results) == 1
    assert results[0].status == "processed"
    assert results[0].chains_applied == ("reverse",)
    assert results[0].output_paths[0].exists()


def test_cli_analyze_extract_tag_and_batch_dry_run(tmp_path: Path) -> None:
    runner = CliRunner()
    src = _make_sine_wav(tmp_path / "demo.wav", duration_sec=0.4)

    res_analyze = runner.invoke(cli_module.cli, ["analyze", str(src), "--json"])
    assert res_analyze.exit_code == 0
    payload = json.loads(res_analyze.output)
    assert payload["sample_rate"] == 22050

    tagged = tmp_path / "tagged.wav"
    res_tag = runner.invoke(
        cli_module.cli, ["tag", str(src), str(tagged), "--bpm", "128", "--key", "Fm"]
    )
    assert res_tag.exit_code == 0
    assert tagged.exists()

    extracted = tmp_path / "extracted.wav"
    res_extract = runner.invoke(cli_module.cli, ["extract", str(src), str(extracted)])
    assert res_extract.exit_code == 0
    assert extracted.exists()

    batch_out = tmp_path / "batch_out"
    res_batch = runner.invoke(
        cli_module.cli,
        ["batch", str(src), "-o", str(batch_out), "--dry-run", "--chain", "reverse"],
    )
    assert res_batch.exit_code == 0
    assert not batch_out.exists()
