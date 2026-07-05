"""DSP module for Tape Saturation."""

import numpy as np

from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _tape_saturation_core(
    input_signal, sample_rate=44100, drive=2.0, warmth=0.1, output_level=1.0
):
    """
    Apply a tape saturation effect to an input signal.

    Args:
        input_signal: Input audio array (mono, normalized to ±1)
        sample_rate: Sample rate in Hz (default 44100)
        drive: Input gain factor (e.g., 2.0 = 2x gain, more saturation)
        warmth: Harmonic distortion amount (e.g., 0.1 = subtle, 0.5 = strong)
        output_level: Output gain factor (e.g., 1.0 = full, 0.5 = half)

    Returns:
        Output audio array with tape saturation applied
    """
    # Ensure input is float64 and normalized
    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)

    # Apply drive (pre-gain)
    driven_signal = signal * drive

    # Tape saturation: tanh soft clip + cubic warmth
    saturated = np.tanh(driven_signal) + warmth * (driven_signal**3)

    # Blend dry and wet (50% each) for natural feel
    output = 0.5 * signal + 0.5 * saturated

    # Apply output level and normalize
    output = output * output_level
    output = normalize_audio(output)

    return output


# Test it


def tape_saturation(
    in_path, out_path, sample_rate=44100, drive=2.0, warmth=0.1, output_level=1.0
):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    # Call core
    processed = _tape_saturation_core(
        data, sample_rate=44100, drive=2.0, warmth=0.1, output_level=1.0
    )

    write_audio(out_path, processed.reshape(-1, 1), sr)
