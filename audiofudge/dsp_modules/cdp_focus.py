"""DSP module for CDP Focus."""

import numpy as np

from .io import read_audio, write_audio
from .librosa_mock import istft, stft
from .utils import normalize_audio


def cdp_focus(
    in_path: str,
    out_path: str,
    mode: str = "focus",
    intensity: float = 2.0,
    fft_size: int = 1024,
) -> None:
    """
    Spectral focusing. Increases the magnitude of dominant spectral peaks
    while suppressing weaker bins.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The focus mode (currently only 'focus' is supported).
        intensity: Exponent applied to the magnitudes to focus them (>1.0 focuses, <1.0 blurs).
        fft_size: FFT window size.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    hop_length = fft_size // 4

    out_chans = []

    for ch in range(num_chans):
        x = data[:, ch]

        # 1. STFT
        S = stft(x, n_fft=fft_size, hop_length=hop_length)
        mag = np.abs(S)
        phase = np.angle(S)

        if mode == "focus":
            # Apply exponent to magnitudes.
            # Normalize magnitudes to [0, 1] for exponentiation
            max_mag = np.max(mag)
            if max_mag > 0:
                mag_norm = mag / max_mag
                mag_focused = mag_norm**intensity
                mag = mag_focused * max_mag

        # 2. ISTFT
        S_mod = mag * np.exp(1j * phase)
        out_signal = istft(S_mod, hop_length=hop_length, length=nsamples)
        out_chans.append(out_signal)

    # Combine channels
    out = np.column_stack(out_chans)

    # Normalize output
    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
