"""Hybrid musical sample extraction using numpy/scipy DSP."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

from .analyze import estimate_musical_key, estimate_periodicity
from .io import read_audio, write_audio
from .tagging import build_metadata_from_file, write_wav_metadata


@dataclass(frozen=True)
class ExtractConfig:
    """Configuration for hybrid musical sample extraction."""

    multi_sample: bool = False
    min_samples: int = 1
    max_samples: int = 5
    min_duration: float = 1.0
    max_duration: float = 8.0
    default_offset: float = 0.0
    default_duration: float = 4.0
    silence_threshold_db: float = -40.0
    periodicity_threshold: float = 0.25
    beats_per_sample: int = 4
    ensure_loop: bool = True
    fade_ms: float = 1.0
    trim_silence: bool = True


@dataclass(frozen=True)
class SampleCandidate:
    """A candidate audio slice identified from a larger source recording."""

    start_sec: float
    end_sec: float
    score: float
    method: str
    bpm: float | None = None
    key: str | None = None
    clip_type: str = "oneshots"

    @property
    def duration(self) -> float:
        """Return candidate duration in seconds."""
        return max(0.0, self.end_sec - self.start_sec)


def trim_silence_bounds(
    samples: np.ndarray,
    sample_rate: int,
    threshold_db: float = -40.0,
    preroll_ms: float = 2.0,
) -> tuple[float, float]:
    """Return (start_sec, end_sec) with leading and trailing silence trimmed."""
    if samples.size == 0 or sample_rate <= 0:
        return 0.0, 0.0
    total_duration = samples.size / sample_rate
    amp_thresh = 10.0 ** (threshold_db / 20.0)
    active = np.flatnonzero(np.abs(samples) >= amp_thresh)
    if active.size == 0:
        return 0.0, total_duration

    preroll = int(round((preroll_ms / 1000.0) * sample_rate))
    start_idx = max(0, int(active[0]) - preroll)
    end_idx = min(samples.size, int(active[-1]) + 1 + preroll)
    if end_idx <= start_idx:
        return 0.0, total_duration
    return round(start_idx / sample_rate, 6), round(end_idx / sample_rate, 6)


def snap_to_zero_crossing(
    samples: np.ndarray,
    sample_rate: int,
    time_sec: float,
    radius_ms: float = 15.0,
) -> float:
    """Nudge a boundary time to the nearest zero-crossing within +/- radius_ms."""
    if samples.size < 2 or sample_rate <= 0:
        return time_sec
    center = int(round(time_sec * sample_rate))
    radius = int(round((radius_ms / 1000.0) * sample_rate))
    lo = max(0, center - radius)
    hi = min(samples.size - 1, center + radius)
    if hi <= lo:
        return time_sec

    segment = samples[lo : hi + 1]
    crossings = np.where(np.signbit(segment[:-1]) != np.signbit(segment[1:]))[0]
    if crossings.size == 0:
        return time_sec
    abs_indices = lo + crossings
    best_idx = int(abs_indices[int(np.argmin(np.abs(abs_indices - center)))])
    return best_idx / sample_rate


def apply_loop_fade_array(
    data: np.ndarray, sample_rate: int, fade_ms: float
) -> np.ndarray:
    """Apply a short linear fade-in and fade-out so both ends reach exact zero."""
    if fade_ms <= 0.0 or data.shape[0] < 2 or sample_rate <= 0:
        return data
    fade_samples = min(int(round((fade_ms / 1000.0) * sample_rate)), data.shape[0] // 2)
    if fade_samples < 2:
        return data

    out = data.copy()
    ramp_in = np.linspace(0.0, 1.0, fade_samples, dtype=np.float32)[:, np.newaxis]
    ramp_out = np.linspace(1.0, 0.0, fade_samples, dtype=np.float32)[:, np.newaxis]
    out[:fade_samples] *= ramp_in
    out[-fade_samples:] *= ramp_out
    return out


def _frame_rms_linear(samples: np.ndarray, frame_len: int, hop_len: int) -> np.ndarray:
    """Compute per-frame linear RMS amplitude aligned with STFT frames."""
    if samples.size == 0:
        return np.zeros(0, dtype=np.float64)
    n_frames = max(1, 1 + max(0, samples.size - frame_len) // hop_len)
    rms = np.empty(n_frames, dtype=np.float64)
    for idx in range(n_frames):
        chunk = samples[idx * hop_len : idx * hop_len + frame_len]
        rms[idx] = (
            float(np.sqrt(np.mean(chunk.astype(np.float64) ** 2)))
            if chunk.size
            else 0.0
        )
    return rms


def _window_rms_db(rms_linear: np.ndarray, start_frame: int, end_frame: int) -> float:
    """Compute RMS loudness in dBFS across a frame span."""
    if end_frame <= start_frame or rms_linear.size == 0:
        return -120.0
    power = float(np.mean(rms_linear[start_frame:end_frame] ** 2))
    return float(20.0 * np.log10(np.sqrt(power) + 1e-12))


def _compute_log_bands(mag: np.ndarray, n_bands: int = 24) -> np.ndarray:
    """Aggregate STFT magnitude bins into log-spaced frequency bands."""
    n_bins, n_frames = mag.shape
    edges = np.unique(np.geomspace(1, max(2, n_bins), num=n_bands + 1).astype(int))
    if edges.size < 2:
        return mag
    bands = np.zeros((edges.size - 1, n_frames), dtype=np.float64)
    for idx in range(edges.size - 1):
        lo, hi = edges[idx], max(edges[idx] + 1, edges[idx + 1])
        bands[idx] = np.mean(mag[lo:hi], axis=0)
    return np.log1p(10.0 * bands)


def _overlaps(
    start_sec: float,
    end_sec: float,
    selected: list[SampleCandidate],
    min_gap: float = 0.05,
) -> bool:
    """Return True if [start_sec, end_sec] overlaps any already-selected candidate."""
    return any(
        start_sec < item.end_sec + min_gap and end_sec > item.start_sec - min_gap
        for item in selected
    )


def _select_non_overlapping(
    candidates: list[SampleCandidate],
    max_samples: int,
    existing: list[SampleCandidate] | None = None,
) -> list[SampleCandidate]:
    """Greedily pick highest-scoring non-overlapping candidates in time order."""
    selected: list[SampleCandidate] = list(existing) if existing else []
    for cand in sorted(candidates, key=lambda c: c.score, reverse=True):
        if len(selected) >= max_samples:
            break
        if not _overlaps(cand.start_sec, cand.end_sec, selected):
            selected.append(cand)
    selected.sort(key=lambda c: c.start_sec)
    return selected


def _find_periodic_candidates(
    onset_env: np.ndarray,
    rms_linear: np.ndarray,
    frame_rate: float,
    total_duration: float,
    beat_period_sec: float,
    config: ExtractConfig,
    max_samples: int,
) -> list[SampleCandidate]:
    """Identify beat-aligned periodic loop candidates."""
    target_dur = beat_period_sec * config.beats_per_sample
    while target_dur < config.min_duration and target_dur * 2.0 <= config.max_duration:
        target_dur *= 2.0
    while target_dur > config.max_duration and target_dur / 2.0 >= config.min_duration:
        target_dur /= 2.0
    target_dur = float(
        np.clip(
            target_dur, config.min_duration, min(config.max_duration, total_duration)
        )
    )

    min_peak_dist = max(1, int(round(beat_period_sec * frame_rate * 0.5)))
    prominence = max(1e-4, float(np.std(onset_env)) * 0.3)
    peaks, _ = signal.find_peaks(
        onset_env, distance=min_peak_dist, prominence=prominence
    )
    if peaks.size == 0:
        return []

    win_frames = max(1, int(round(target_dur * frame_rate)))
    onset_max = float(np.max(onset_env)) + 1e-9
    raw: list[SampleCandidate] = []
    for peak in peaks:
        start_sec = peak / frame_rate
        end_sec = min(start_sec + target_dur, total_duration)
        if (
            end_sec - start_sec < config.min_duration
            or start_sec + target_dur > total_duration + 0.05
        ):
            continue
        mean_db = _window_rms_db(
            rms_linear, int(peak), min(rms_linear.size, int(peak) + win_frames)
        )
        if mean_db < config.silence_threshold_db:
            continue
        energy_score = float(
            np.clip((mean_db - config.silence_threshold_db) / 40.0, 0.0, 1.0)
        )
        score = 0.6 * float(onset_env[peak] / onset_max) + 0.4 * energy_score
        raw.append(SampleCandidate(start_sec, end_sec, score, "periodic"))

    return _select_non_overlapping(raw, max_samples)


def _find_novelty_candidates(
    bands: np.ndarray,
    rms_linear: np.ndarray,
    frame_rate: float,
    total_duration: float,
    config: ExtractConfig,
    max_samples: int,
) -> list[SampleCandidate]:
    """Identify sample boundaries from timbral cosine-distance novelty peaks."""
    n_frames = bands.shape[1]
    if n_frames < 4:
        return []

    normed = bands / (np.linalg.norm(bands, axis=0, keepdims=True) + 1e-9)
    cos_sim = np.sum(normed[:, 1:] * normed[:, :-1], axis=0)
    novelty = np.concatenate([[0.0], np.clip(1.0 - cos_sim, 0.0, 2.0)])
    novelty_smooth = ndimage.gaussian_filter1d(
        novelty, sigma=max(1.0, frame_rate * 0.15)
    )

    min_dist = max(1, int(round(config.min_duration * frame_rate)))
    prominence = max(0.01, float(np.std(novelty_smooth)) * 0.5)
    peaks, props = signal.find_peaks(
        novelty_smooth, distance=min_dist, prominence=prominence
    )
    if peaks.size == 0:
        return []

    boundaries = [0] + [int(p) for p in peaks] + [n_frames - 1]
    peak_prom = {int(p): float(pr) for p, pr in zip(peaks, props["prominences"])}
    max_prom = max(peak_prom.values()) + 1e-9
    raw: list[SampleCandidate] = []
    for idx in range(len(boundaries) - 1):
        b_start, b_end = boundaries[idx], boundaries[idx + 1]
        start_sec = b_start / frame_rate
        end_sec = min(
            total_duration, b_end / frame_rate, start_sec + config.max_duration
        )
        if end_sec - start_sec < config.min_duration:
            continue
        b_end = min(n_frames, int(round(end_sec * frame_rate)))
        mean_db = _window_rms_db(rms_linear, b_start, b_end)
        if mean_db < config.silence_threshold_db:
            continue
        energy_score = float(
            np.clip((mean_db - config.silence_threshold_db) / 40.0, 0.0, 1.0)
        )
        score = 0.55 * (peak_prom.get(b_start, 0.0) / max_prom) + 0.45 * energy_score
        raw.append(SampleCandidate(start_sec, end_sec, score, "novelty"))

    return _select_non_overlapping(raw, max_samples)


def _find_steady_state_candidates(
    bands: np.ndarray,
    rms_linear: np.ndarray,
    frame_rate: float,
    total_duration: float,
    config: ExtractConfig,
    existing: list[SampleCandidate],
    max_samples: int,
) -> list[SampleCandidate]:
    """Identify low-variance spectral regions suitable for ambient pads/textures."""
    target_dur = float(
        np.clip(
            config.default_duration,
            config.min_duration,
            min(config.max_duration, total_duration),
        )
    )
    win_frames = max(2, int(round(target_dur * frame_rate)))
    step_frames = max(1, int(round(max(0.25, target_dur / 4.0) * frame_rate)))
    n_frames = min(bands.shape[1], rms_linear.size)
    if n_frames < win_frames:
        return existing

    raw: list[SampleCandidate] = []
    for f_start in range(0, n_frames - win_frames + 1, step_frames):
        f_end = f_start + win_frames
        mean_db = _window_rms_db(rms_linear, f_start, f_end)
        if mean_db < config.silence_threshold_db:
            continue
        spectral_var = float(np.mean(np.var(bands[:, f_start:f_end], axis=1)))
        energy_score = float(
            np.clip((mean_db - config.silence_threshold_db) / 40.0, 0.0, 1.0)
        )
        score = 0.5 * energy_score + 0.5 * (1.0 / (1.0 + spectral_var))
        start_sec = f_start / frame_rate
        raw.append(
            SampleCandidate(
                start_sec,
                min(total_duration, start_sec + target_dur),
                score,
                "steady_state",
            )
        )

    return _select_non_overlapping(raw, max_samples, existing=existing)


def _fallback_candidate(
    total_duration: float, config: ExtractConfig
) -> SampleCandidate:
    """Return a single fallback slice when no DSP candidates pass thresholds."""
    if total_duration <= 0.0:
        return SampleCandidate(0.0, 0.0, 0.0, "fallback")
    if total_duration < config.min_duration:
        return SampleCandidate(0.0, total_duration, 0.0, "fallback")
    dur = float(
        np.clip(
            config.default_duration,
            config.min_duration,
            min(config.max_duration, total_duration),
        )
    )
    start = min(config.default_offset, max(0.0, total_duration - dur))
    end = min(total_duration, start + dur)
    return SampleCandidate(round(start, 6), round(end, 6), 0.0, "fallback")


def _select_arbitrary_candidates(
    total_duration: float,
    config: ExtractConfig,
    target_count: int,
    existing: list[SampleCandidate],
) -> list[SampleCandidate]:
    """Fill remaining slots up to target_count with evenly spaced or gap-filling slices."""
    if total_duration <= 0.0:
        return list(existing)
    if total_duration < config.min_duration:
        return (
            list(existing)
            if existing
            else [_fallback_candidate(total_duration, config)]
        )

    selected = sorted(existing, key=lambda c: c.start_sec)
    if len(selected) >= target_count:
        return selected

    slice_dur = float(
        np.clip(
            config.default_duration,
            config.min_duration,
            min(config.max_duration, total_duration),
        )
    )
    if not selected:
        if target_count * slice_dur > total_duration:
            slice_dur = min(
                max(config.min_duration, total_duration / target_count),
                config.max_duration,
                total_duration,
            )
        count = min(target_count, max(1, int(total_duration // slice_dur)))
        stride = (total_duration - slice_dur) / (count - 1) if count > 1 else 0.0
        return [
            SampleCandidate(
                round(idx * stride, 6),
                round(min(total_duration, idx * stride + slice_dur), 6),
                0.0,
                "arbitrary" if config.multi_sample else "fallback",
            )
            for idx in range(count)
        ]

    cursor = 0.0
    for item in list(selected):
        pos = cursor
        while (
            len(selected) < target_count and item.start_sec - pos >= config.min_duration
        ):
            dur = min(slice_dur, item.start_sec - pos)
            selected.append(
                SampleCandidate(round(pos, 6), round(pos + dur, 6), 0.0, "arbitrary")
            )
            pos += dur
        cursor = max(cursor, item.end_sec)
    pos = cursor
    while len(selected) < target_count and total_duration - pos >= config.min_duration:
        dur = min(slice_dur, total_duration - pos)
        selected.append(
            SampleCandidate(round(pos, 6), round(pos + dur, 6), 0.0, "arbitrary")
        )
        pos += dur
    selected.sort(key=lambda c: c.start_sec)
    return selected


def _clip_type_for_method(method: str) -> str:
    """Map extraction method name to clip category."""
    return {"periodic": "loops", "steady_state": "pads"}.get(method, "oneshots")


def _passthrough_candidate(
    samples: np.ndarray, sample_rate: int, cfg: ExtractConfig
) -> list[SampleCandidate]:
    """Build a single passthrough or silence-trimmed candidate for short files."""
    total_duration = samples.size / sample_rate
    start_sec, end_sec = 0.0, round(total_duration, 6)
    method = "passthrough"
    if cfg.trim_silence:
        t_start, t_end = trim_silence_bounds(
            samples, sample_rate, cfg.silence_threshold_db
        )
        if t_end - t_start > 0.05 and (t_start > 0.01 or total_duration - t_end > 0.01):
            start_sec, end_sec = t_start, t_end
            method = "trimmed"
    seg = samples[int(start_sec * sample_rate) : int(end_sec * sample_rate)]
    return [
        SampleCandidate(
            start_sec=start_sec,
            end_sec=end_sec,
            score=1.0,
            method=method,
            key=estimate_musical_key(seg, sample_rate),
            clip_type="oneshots",
        )
    ]


def _polish_candidates(
    selected: list[SampleCandidate],
    samples: np.ndarray,
    sample_rate: int,
    detected_bpm: float | None,
    cfg: ExtractConfig,
) -> list[SampleCandidate]:
    """Snap candidate bounds to zero-crossings and annotate key/BPM/clip_type."""
    total_duration = samples.size / sample_rate
    polished: list[SampleCandidate] = []
    for cand in selected:
        snapped_start = snap_to_zero_crossing(samples, sample_rate, cand.start_sec)
        snapped_end = snap_to_zero_crossing(samples, sample_rate, cand.end_sec)
        if not (cfg.min_duration <= snapped_end - snapped_start <= cfg.max_duration):
            snapped_start, snapped_end = cand.start_sec, cand.end_sec
        final_start = round(max(0.0, snapped_start), 6)
        final_end = round(min(total_duration, snapped_end), 6)
        seg = samples[int(final_start * sample_rate) : int(final_end * sample_rate)]
        polished.append(
            SampleCandidate(
                start_sec=final_start,
                end_sec=final_end,
                score=round(cand.score, 4),
                method=cand.method,
                bpm=detected_bpm if cand.method == "periodic" else None,
                key=estimate_musical_key(seg, sample_rate),
                clip_type=_clip_type_for_method(cand.method),
            )
        )
    return polished


def analyze_candidates(
    samples: np.ndarray,
    sample_rate: int,
    config: ExtractConfig | None = None,
) -> list[SampleCandidate]:
    """Identify candidate samples from a mono waveform using hybrid DSP."""
    cfg = config or ExtractConfig()
    if samples.size == 0 or sample_rate <= 0:
        return []

    total_duration = samples.size / sample_rate
    if total_duration <= cfg.max_duration:
        return _passthrough_candidate(samples, sample_rate, cfg)

    target_min = cfg.min_samples if cfg.multi_sample else 1
    target_max = cfg.max_samples if cfg.multi_sample else 1

    nperseg = min(1024, samples.size)
    hop = max(1, nperseg - nperseg // 2)
    frame_rate = sample_rate / hop
    _, _, zxx = signal.stft(
        samples, fs=sample_rate, nperseg=nperseg, noverlap=nperseg // 2
    )
    mag = np.abs(zxx)
    rms_linear = _frame_rms_linear(samples, nperseg, hop)
    n_frames = min(mag.shape[1], rms_linear.size)
    mag, rms_linear = mag[:, :n_frames], rms_linear[:n_frames]

    peak_db = (
        float(20.0 * np.log10(float(np.max(rms_linear)) + 1e-12))
        if n_frames > 0
        else -120.0
    )
    if n_frames == 0 or peak_db < cfg.silence_threshold_db:
        return _select_arbitrary_candidates(total_duration, cfg, target_min, [])

    log_mag = np.log1p(10.0 * mag)
    flux = np.zeros(n_frames, dtype=np.float64)
    if n_frames > 1:
        flux[1:] = np.maximum(0.0, np.diff(log_mag, axis=1)).sum(axis=0)

    confidence, beat_period = estimate_periodicity(flux, frame_rate)
    detected_bpm: float | None = None
    selected: list[SampleCandidate] = []
    if confidence >= cfg.periodicity_threshold and beat_period is not None:
        detected_bpm = round(60.0 / beat_period, 1)
        selected = _find_periodic_candidates(
            flux, rms_linear, frame_rate, total_duration, beat_period, cfg, target_max
        )

    if not selected:
        bands = _compute_log_bands(mag)
        selected = _find_novelty_candidates(
            bands, rms_linear, frame_rate, total_duration, cfg, target_max
        )
        if len(selected) < target_max:
            selected = _find_steady_state_candidates(
                bands, rms_linear, frame_rate, total_duration, cfg, selected, target_max
            )

    if len(selected) < target_min:
        selected = _select_arbitrary_candidates(
            total_duration, cfg, target_min, selected
        )
    if not selected:
        return [_fallback_candidate(total_duration, cfg)]

    return _polish_candidates(
        selected[:target_max], samples, sample_rate, detected_bpm, cfg
    )


def extract_samples(
    in_path: str,
    out_path: str,
    multi_sample: bool = False,
    min_samples: int = 1,
    max_samples: int = 5,
    min_duration: float = 1.0,
    max_duration: float = 8.0,
    fade_ms: float = 1.0,
    ensure_loop: bool = True,
    trim_silence: bool = True,
    tag_metadata: bool = True,
    write_smpl: bool = True,
) -> list[Path]:
    """Extract musical sample(s) from an audio file and write them to disk."""
    data, sample_rate = read_audio(in_path)
    mono = np.mean(data, axis=1) if data.shape[1] > 1 else data[:, 0]
    cfg = ExtractConfig(
        multi_sample=multi_sample,
        min_samples=min_samples,
        max_samples=max_samples,
        min_duration=min_duration,
        max_duration=max_duration,
        fade_ms=fade_ms,
        ensure_loop=ensure_loop,
        trim_silence=trim_silence,
    )
    candidates = analyze_candidates(mono, sample_rate, cfg)
    if not candidates:
        raise RuntimeError(f"No audio candidates could be extracted from: {in_path}")

    base_out = Path(out_path)
    written: list[Path] = []
    for idx, cand in enumerate(candidates, start=1):
        start_idx = max(0, int(round(cand.start_sec * sample_rate)))
        end_idx = min(data.shape[0], int(round(cand.end_sec * sample_rate)))
        chunk = data[start_idx:end_idx]
        if ensure_loop and fade_ms > 0.0:
            chunk = apply_loop_fade_array(chunk, sample_rate, fade_ms)

        target = (
            base_out
            if len(candidates) == 1
            else base_out.with_name(f"{base_out.stem}_{idx:02d}{base_out.suffix}")
        )
        write_audio(str(target), chunk, sample_rate)
        if tag_metadata and target.suffix.lower() == ".wav" and target.exists():
            meta = build_metadata_from_file(
                in_path, bpm=cand.bpm, key=cand.key, dsp_chain=f"extract({cand.method})"
            )
            write_wav_metadata(target, meta, write_smpl=write_smpl)
        written.append(target)

    return written
