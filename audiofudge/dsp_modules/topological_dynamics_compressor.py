"""DSP module for Topological Dynamics Compressor."""

import numpy as np
import scipy.signal

from .io import read_audio, write_audio


def _topological_compressor_core(
    input_file, output_file, threshold=-20, ratio=4.0, persistence_scale=0.1
):
    """
    Dynamics compressor approximating topological features without persistent homology.

    Parameters:
    - input_file: Input WAV file
    - output_file: Output WAV file
    - threshold: dB threshold (default -20)
    - ratio: Compression ratio (default 4.0)
    - persistence_scale: Minimum prominence for significant peaks (default 0.1)
    """
    # Read WAV
    data, sample_rate = read_audio(input_file)
    if len(data.shape) > 1:
        data = np.mean(data, axis=1)
    data = data.astype(float)

    # Approximate topological features with peak detection
    envelope = np.abs(data)
    peaks, properties = scipy.signal.find_peaks(
        envelope, height=persistence_scale, prominence=persistence_scale
    )
    prominences = properties["prominences"]
    persistent_mask = prominences > persistence_scale  # Filter by prominence
    time_indices = peaks[persistent_mask]

    # Envelope based on persistent-like peaks
    smoothed_envelope = np.copy(envelope)
    for idx in time_indices:
        window = slice(max(0, idx - 50), min(len(data), idx + 50))
        smoothed_envelope[window] = np.maximum(smoothed_envelope[window], envelope[idx])

    # Smooth with attack/release
    attack = 0.01
    release = 0.1
    attack_coeff = np.exp(-1.0 / (attack * sample_rate))
    release_coeff = np.exp(-1.0 / (release * sample_rate))
    for i in range(1, len(smoothed_envelope)):
        coeff = (
            attack_coeff
            if smoothed_envelope[i] > smoothed_envelope[i - 1]
            else release_coeff
        )
        smoothed_envelope[i] = (
            coeff * smoothed_envelope[i - 1] + (1 - coeff) * smoothed_envelope[i]
        )

    # Gain reduction
    envelope_db = 20 * np.log10(np.maximum(smoothed_envelope, 1e-10))
    gain_db = np.zeros_like(envelope_db)
    above_threshold = envelope_db > threshold
    gain_db[above_threshold] = (
        threshold
        + (envelope_db[above_threshold] - threshold) / ratio
        - envelope_db[above_threshold]
    )
    gain_linear = 10 ** (gain_db / 20.0)

    # Apply gain
    output = data * gain_linear

    # Normalize and write WAV using the wrapper
    output = output / (np.max(np.abs(output)) * 1.1 + 1e-10)
    # write_audio handles float32 implicitly and standardizes output
    write_audio(output_file, output, sample_rate)


def main():
    input_file = "input.wav"  # Replace with your WAV
    output_file = "topological_compressed.wav"
    topological_compressor(
        input_file, output_file, threshold=-20, ratio=4.0, persistence_scale=0.1
    )


def write_audio_compat(path, sr, data):
    write_audio(path, data.reshape(-1, 1), sr)


def topological_compressor(
    in_path, out_path, threshold=-20, ratio=4.0, persistence_scale=0.1
):
    _topological_compressor_core(
        in_path, out_path, threshold=-20, ratio=4.0, persistence_scale=0.1
    )
