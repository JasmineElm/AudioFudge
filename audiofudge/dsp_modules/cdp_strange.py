"""DSP module for CDP Strange operations."""

import numpy as np

from .io import read_audio, write_audio
from .librosa_mock import istft, stft
from .utils import normalize_audio


def cdp_strange(
    in_path: str,
    out_path: str,
    mode: str = "invert",
    mix: float = 1.0,
    fft_size: int = 2048,
) -> None:
    """
    Strange spectral operations.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The strange mode (currently only 'invert' is supported).
        mix: Dry/wet mix (0.0 to 1.0).
        fft_size: FFT window size.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    hop_length = fft_size // 4

    out_chans = []

    for ch in range(num_chans):
        x = data[:, ch]

        S = stft(x, n_fft=fft_size, hop_length=hop_length)
        mag = np.abs(S)
        phase = np.angle(S)

        if mode == "invert":
            # Invert the magnitude spectrum.
            # Loudest bins become quietest, quietest become loudest.
            max_mag = np.max(mag)
            if max_mag > 0:
                # Add a tiny epsilon to avoid divide by zero if needed,
                # but simple inversion: mag_inv = max_mag - mag
                mag_inv = max_mag - mag
                mag_mod = (mag * (1.0 - mix)) + (mag_inv * mix)
            else:
                mag_mod = mag
        else:
            mag_mod = mag

        S_mod = mag_mod * np.exp(1j * phase)
        out_signal = istft(S_mod, hop_length=hop_length, length=nsamples)
        out_chans.append(out_signal)

    out = np.column_stack(out_chans)

    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
