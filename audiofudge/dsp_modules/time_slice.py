"""DSP module for Time Slice."""

import numpy as np

from .io import read_audio, write_audio
from .utils import ensure_mono


def get_dominant_frequency(window, sample_rate):
    """Find the dominant frequency in a time window."""
    fft_result = np.fft.rfft(window)
    mag = np.abs(fft_result)
    freqs = np.fft.rfftfreq(len(window), 1 / sample_rate)
    dominant_idx = np.argmax(mag)  # Index of max magnitude
    return freqs[dominant_idx]


def time_slice_to_sines(signal, sample_rate, window_size=512):
    window_size = int(window_size)
    num_windows = len(signal) // window_size
    output = np.zeros(num_windows * window_size, dtype=np.float32)

    for i in range(num_windows):
        start = i * window_size
        end = start + window_size
        window = signal[start:end]

        if len(window) == window_size:  # Full window check
            # Get dominant frequency
            freq = get_dominant_frequency(window, sample_rate)

            # Generate sine tone
            t = np.linspace(0, window_size / sample_rate, window_size, endpoint=False)
            sine = np.sin(2 * np.pi * freq * t)

            # Match amplitude to window's energy
            window_energy = np.mean(np.abs(window))
            sine = sine * window_energy

            output[start:end] = sine

    # Trim to match original length if needed
    if len(output) > len(signal):
        output = output[: len(signal)]
    elif len(output) < len(signal):
        output = np.pad(output, (0, len(signal) - len(output)), "constant")

    return output


def main(in_path, out_path, window_size=512):
    signal, sample_rate = read_audio(in_path)
    signal = ensure_mono(signal)

    morphed_signal = time_slice_to_sines(signal, sample_rate, window_size=window_size)

    morphed_signal = np.clip(morphed_signal, -1.0, 1.0)
    write_audio(out_path, morphed_signal.reshape(-1, 1), sample_rate)
