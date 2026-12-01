"""DSP module for Frequency Splicer."""

import numpy as np

from .io import read_audio, write_audio
from .utils import ensure_mono


def load_wav(file_path):
    data, sr = read_audio(file_path)
    data = ensure_mono(data)
    return data, sr


def save_wav(file_path, data, sr):
    data = np.clip(data, -1.0, 1.0)
    write_audio(file_path, data.reshape(-1, 1), sr)


def splice_spectrum(signal, sr, interval_type="octave", base_freq=100):
    """Splice and average the frequency spectrum."""
    base_freq = float(base_freq)
    # FFT
    fft_result = np.fft.rfft(signal)
    freqs = np.fft.rfftfreq(len(signal), 1 / sr)
    mag = np.abs(fft_result)
    phase = np.angle(fft_result)

    # Define frequency intervals
    if interval_type == "octave":
        # Octave intervals starting from base_freq (e.g., 100–200, 200–400, 400–800 Hz)
        max_freq = sr / 2  # Nyquist
        bounds = [base_freq]
        while bounds[-1] < max_freq:
            bounds.append(bounds[-1] * 2)
        bounds.append(max_freq)
    elif interval_type == "fixed":
        # Fixed intervals (e.g., 500 Hz wide)
        bounds = np.arange(0, sr / 2 + 500, 500).tolist()
    else:
        raise ValueError(f"Unknown interval_type: {interval_type}")

    # Splice and average
    new_mag = np.zeros_like(mag)
    new_phase = np.zeros_like(phase)

    for i in range(len(bounds) - 1):
        low = bounds[i]
        high = bounds[i + 1]
        mask = (freqs >= low) & (freqs < high)
        if np.any(mask):
            avg_mag = np.mean(mag[mask]) if np.sum(mask) > 0 else 0
            avg_phase = np.mean(phase[mask]) if np.sum(mask) > 0 else 0
            new_mag[mask] = avg_mag
            new_phase[mask] = avg_phase

    # Reconstruct complex spectrum
    new_fft = new_mag * np.exp(1j * new_phase)
    morphed_signal = np.fft.irfft(new_fft, n=len(signal))

    return morphed_signal


def _create_morphed_signal_core(
    input_file, output_file, interval_type="octave", base_freq=100
):
    signal, sr = load_wav(input_file)
    signal_length = len(signal)

    morphed_signal = splice_spectrum(
        signal, sr, interval_type=interval_type, base_freq=base_freq
    )

    # Match original length (should be close already, but just in case)
    if len(morphed_signal) > signal_length:
        morphed_signal = morphed_signal[:signal_length]
    elif len(morphed_signal) < signal_length:
        morphed_signal = np.pad(
            morphed_signal, (0, signal_length - len(morphed_signal)), "constant"
        )

    save_wav(output_file, morphed_signal, sr)


def create_morphed_signal(in_path, out_path, interval_type="octave", base_freq=100):
    _create_morphed_signal_core(
        in_path, out_path, interval_type=interval_type, base_freq=base_freq
    )
