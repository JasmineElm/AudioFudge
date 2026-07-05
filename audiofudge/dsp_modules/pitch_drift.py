"""DSP module for Pitch Drift."""

import numpy as np
from scipy import interpolate

from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _pitch_drift_core(
    input_signal, sample_rate=44100, drift_depth=0.1, drift_rate=0.05
):
    """
    Apply a slow, random pitch drift to an input signal efficiently.

    Args:
        input_signal: Input audio array (mono, normalized to ±1)
        sample_rate: Sample rate in Hz (default 44100)
        drift_depth: Max pitch shift in semitones (e.g., 0.1 = ±0.1 semitones)
        drift_rate: LFO rate in Hz (e.g., 0.05 = slow drift over 20s)

    Returns:
        Output audio array with smooth pitch drift applied
    """
    # Ensure input is float64 and normalized
    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)

    total_samples = len(signal)
    t = np.linspace(0, total_samples / sample_rate, total_samples, endpoint=False)

    # Generate slow stochastic LFO for pitch shift (in semitones)
    lfo = np.random.normal(0, 1, total_samples)
    lfo = np.convolve(lfo, np.ones(500) / 500, mode="same")  # Smooth over ~11ms
    pitch_shift = drift_depth * np.sin(
        2 * np.pi * drift_rate * t + lfo
    )  # ±drift_depth semitones

    # Convert semitones to speed (2^(semitones/12))
    speed = 2 ** (pitch_shift / 12.0)

    # Create warped time axis (cumulative speed change)
    warped_time = np.cumsum(1.0 / speed)  # Inverse speed = time stretch
    warped_time = warped_time * (
        total_samples / warped_time[-1]
    )  # Normalize to original length

    # Interpolate original signal onto warped time
    interp_func = interpolate.interp1d(
        np.arange(total_samples),
        signal,
        kind="linear",
        bounds_error=False,
        fill_value=0,
    )
    output = interp_func(warped_time)

    # Normalize
    output = normalize_audio(output)

    return output


# Test it


def pitch_drift(in_path, out_path, sample_rate=44100, drift_depth=0.1, drift_rate=0.05):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    # Call core
    processed = _pitch_drift_core(
        data, sample_rate=44100, drift_depth=0.1, drift_rate=0.05
    )

    write_audio(out_path, processed.reshape(-1, 1), sr)
