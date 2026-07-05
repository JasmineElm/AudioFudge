"""DSP module for Pitch Flutter."""

import numpy as np
from scipy import interpolate

from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _flutter_core(
    input_signal, sample_rate=44100, base_rate=5.0, rate_diff=1.0, depth=0.05
):
    """
    Apply a flutter effect with dual-sine LFO modulation to an input signal.

    Args:
        input_signal: Input audio array (mono, normalized to ±1)
        sample_rate: Sample rate in Hz (default 44100)
        base_rate: Base LFO frequency in Hz (e.g., 5.0 = 5 Hz)
        rate_diff: Frequency difference between LFOs in Hz (e.g., 1.0 = 1 Hz diff)
        depth: Modulation depth (e.g., 0.05 = ±5% speed variation, ~1-10 Hz range)

    Returns:
        Output audio array with flutter effect applied
    """
    # Ensure input is float64 and normalized
    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)

    total_samples = len(signal)
    t = np.linspace(0, total_samples / sample_rate, total_samples, endpoint=False)

    # Generate dual-sine LFO for flutter
    lfo1 = np.sin(2 * np.pi * base_rate * t)  # Base frequency (e.g., 5 Hz)
    lfo2 = np.sin(
        2 * np.pi * (base_rate + rate_diff) * t
    )  # Offset frequency (e.g., 6 Hz)
    lfo = (lfo1 + lfo2) / 2.0  # Combine, average amplitude

    # Map LFO to speed variation (±depth, e.g., 0.95 to 1.05 for depth=0.05)
    speed = 1.0 + (depth * lfo)  # Speed range: 1 ± depth

    # Create warped time axis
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


def flutter(
    in_path, out_path, sample_rate=44100, base_rate=5.0, rate_diff=1.0, depth=0.05
):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    # Call core
    processed = _flutter_core(
        data, sample_rate=44100, base_rate=5.0, rate_diff=1.0, depth=0.05
    )

    write_audio(out_path, processed.reshape(-1, 1), sr)
