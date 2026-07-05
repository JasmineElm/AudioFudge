"""Common DSP utilities."""

import numpy as np


def ensure_mono(audio: np.ndarray) -> np.ndarray:
    """Converts multi-channel audio to mono by averaging channels."""
    if audio.ndim > 1:
        return np.mean(audio, axis=1)
    return audio


def normalize_audio(audio: np.ndarray, threshold: float = 1e-9) -> np.ndarray:
    """Normalizes audio to [-1.0, 1.0]."""
    peak = np.max(np.abs(audio))
    if peak > threshold:
        return audio / peak
    return audio


def mix_dry_wet(dry: np.ndarray, wet: np.ndarray, wet_mix: float) -> np.ndarray:
    """Mixes dry and wet signals based on a wet mix ratio (0.0 to 1.0)."""
    return (1.0 - wet_mix) * dry + wet_mix * wet
