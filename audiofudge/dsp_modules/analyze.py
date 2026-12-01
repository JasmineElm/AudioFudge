"""Audio analysis utilities: key, BPM, periodicity, levels, and dual-mono detection."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import signal

from .io import read_audio

_PITCH_CLASSES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_KS_MAJOR = np.array(
    [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
    dtype=np.float64,
)
_KS_MINOR = np.array(
    [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17],
    dtype=np.float64,
)


@dataclass(frozen=True)
class AudioAnalysis:
    """Summary of acoustic and musical properties for an audio file."""

    duration_sec: float
    sample_rate: int
    channels: int
    peak_db: float
    rms_db: float
    is_dual_mono: bool
    bpm: float | None
    periodicity_confidence: float
    musical_key: str | None


def _compute_chroma(samples: np.ndarray, sample_rate: int) -> np.ndarray | None:
    """Compute a 12-bin pitch-class chroma vector from mono samples."""
    nperseg = min(4096, samples.size)
    freqs, _, zxx = signal.stft(
        samples, fs=sample_rate, nperseg=nperseg, noverlap=nperseg // 2
    )
    power = np.mean(np.abs(zxx) ** 2, axis=1)
    mask = (freqs >= 65.0) & (freqs <= 2093.0)
    if not np.any(mask):
        return None

    midi = np.round(69.0 + 12.0 * np.log2(freqs[mask] / 440.0)).astype(int)
    pitch_classes = midi % 12
    valid_power = power[mask]
    chroma = np.array(
        [float(np.sum(valid_power[pitch_classes == pc])) for pc in range(12)],
        dtype=np.float64,
    )
    total = float(np.sum(chroma))
    if total <= 1e-12 or float(np.std(chroma)) / (total / 12.0 + 1e-12) < 0.35:
        return None
    return chroma


def estimate_musical_key(samples: np.ndarray, sample_rate: int) -> str | None:
    """Estimate musical key (e.g. 'C', 'Am', 'F#m') via Krumhansl-Schmuckler profiles."""
    if samples.size < 2048 or sample_rate <= 0:
        return None
    rms = float(np.sqrt(np.mean(samples.astype(np.float64) ** 2)))
    if rms < 1e-4:
        return None

    chroma = _compute_chroma(samples, sample_rate)
    if chroma is None:
        return None

    chroma_centered = chroma - float(np.mean(chroma))
    chroma_norm = float(np.linalg.norm(chroma_centered))
    if chroma_norm <= 1e-12:
        return None

    best_corr = -1.0
    best_label: str | None = None
    for shift in range(12):
        for profile, suffix in ((_KS_MAJOR, ""), (_KS_MINOR, "m")):
            rotated = np.roll(profile, shift)
            prof_centered = rotated - float(np.mean(rotated))
            denom = chroma_norm * float(np.linalg.norm(prof_centered))
            if denom <= 1e-12:
                continue
            corr = float(np.dot(chroma_centered, prof_centered) / denom)
            if corr > best_corr:
                best_corr = corr
                best_label = f"{_PITCH_CLASSES[shift]}{suffix}"

    return best_label if best_corr >= 0.45 else None


def compute_onset_envelope(
    samples: np.ndarray, sample_rate: int
) -> tuple[np.ndarray, float]:
    """Compute a spectral-flux onset strength envelope and its frame rate (Hz)."""
    if samples.size < 64 or sample_rate <= 0:
        return np.zeros(0, dtype=np.float64), 0.0
    nperseg = min(1024, samples.size)
    noverlap = nperseg // 2
    hop = max(1, nperseg - noverlap)
    frame_rate = sample_rate / hop

    _, _, zxx = signal.stft(samples, fs=sample_rate, nperseg=nperseg, noverlap=noverlap)
    log_mag = np.log1p(10.0 * np.abs(zxx))
    flux = np.zeros(log_mag.shape[1], dtype=np.float64)
    if log_mag.shape[1] > 1:
        flux[1:] = np.maximum(0.0, np.diff(log_mag, axis=1)).sum(axis=0)
    return flux, frame_rate


def estimate_periodicity(
    onset_env: np.ndarray,
    frame_rate: float,
    min_bpm: float = 60.0,
    max_bpm: float = 180.0,
) -> tuple[float, float | None]:
    """Estimate rhythmic periodicity confidence (0..1) and beat period in seconds."""
    if onset_env.size < 8 or frame_rate <= 0.0:
        return 0.0, None

    centered = onset_env - float(np.mean(onset_env))
    energy = float(np.dot(centered, centered))
    if energy <= 1e-9:
        return 0.0, None

    autocorr = signal.correlate(centered, centered, mode="full")[onset_env.size - 1 :]
    autocorr = autocorr / energy

    min_lag = max(1, int(round((60.0 / max_bpm) * frame_rate)))
    max_lag = min(autocorr.size - 1, int(round((60.0 / min_bpm) * frame_rate)))
    if min_lag >= max_lag:
        return 0.0, None

    window = autocorr[min_lag : max_lag + 1]
    peaks, _ = signal.find_peaks(window)
    best_rel = (
        int(peaks[int(np.argmax(window[peaks]))])
        if peaks.size > 0
        else int(np.argmax(window))
    )
    confidence = float(np.clip(window[best_rel], 0.0, 1.0))
    return confidence, (min_lag + best_rel) / frame_rate


def detect_dual_mono(data: np.ndarray, correlation_threshold: float = 0.995) -> bool:
    """Return True if audio data is mono or effectively dual-mono stereo (L ~= R)."""
    if data.ndim == 1 or data.shape[1] == 1:
        return True
    if data.shape[1] != 2 or data.shape[0] < 64:
        return False

    left = data[:, 0].astype(np.float64)
    right = data[:, 1].astype(np.float64)
    left_rms = float(np.sqrt(np.mean(left**2)))
    right_rms = float(np.sqrt(np.mean(right**2)))
    if left_rms < 1e-6 and right_rms < 1e-6:
        return True
    if left_rms < 1e-6 or right_rms < 1e-6:
        return False
    if min(left_rms, right_rms) / max(left_rms, right_rms) < 0.94:
        return False

    left_c = left - float(np.mean(left))
    right_c = right - float(np.mean(right))
    denom = float(np.linalg.norm(left_c) * np.linalg.norm(right_c))
    if denom <= 1e-12:
        return True
    return float(np.dot(left_c, right_c) / denom) >= correlation_threshold


def analyze_audio(
    in_path: str | Path, periodicity_threshold: float = 0.25
) -> AudioAnalysis:
    """Analyze an audio file for levels, dual-mono status, BPM, and musical key."""
    data, sample_rate = read_audio(str(in_path))
    num_samples, channels = data.shape
    duration_sec = num_samples / sample_rate if sample_rate > 0 else 0.0

    peak = float(np.max(np.abs(data))) if data.size > 0 else 0.0
    rms = (
        float(np.sqrt(np.mean(data.astype(np.float64) ** 2))) if data.size > 0 else 0.0
    )
    peak_db = float(20.0 * np.log10(peak + 1e-12)) if peak > 0.0 else -120.0
    rms_db = float(20.0 * np.log10(rms + 1e-12)) if rms > 0.0 else -120.0

    mono = np.mean(data, axis=1) if channels > 1 else data[:, 0]
    onset_env, frame_rate = compute_onset_envelope(mono, sample_rate)
    confidence, beat_period = estimate_periodicity(onset_env, frame_rate)
    bpm = (
        round(60.0 / beat_period, 1)
        if confidence >= periodicity_threshold and beat_period is not None
        else None
    )
    musical_key = estimate_musical_key(mono, sample_rate)

    return AudioAnalysis(
        duration_sec=round(duration_sec, 4),
        sample_rate=sample_rate,
        channels=channels,
        peak_db=round(peak_db, 2),
        rms_db=round(rms_db, 2),
        is_dual_mono=detect_dual_mono(data),
        bpm=bpm,
        periodicity_confidence=round(confidence, 4),
        musical_key=musical_key,
    )
