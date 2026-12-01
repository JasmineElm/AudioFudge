"""DSP module for CDP Phase Vocoder operations."""

import numpy as np

from .io import read_audio, write_audio
from .librosa_mock import istft, stft
from .utils import normalize_audio


def cdp_pvoc(
    in_path: str,
    out_path: str,
    mode: str = "extract",
    lo_bin: int = 10,
    hi_bin: int = 100,
    fft_size: int = 2048,
) -> None:
    """
    Phase vocoder manipulation. Acts as a spectral extractor or brick-wall FFT bandpass.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The pvoc mode (currently only 'extract' is supported).
        lo_bin: The lowest FFT bin to extract.
        hi_bin: The highest FFT bin to extract.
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

        num_bins, _num_frames = mag.shape

        if mode == "extract":
            # Zero out bins outside the target range
            low = max(0, lo_bin)
            high = min(num_bins, hi_bin)

            mag[:low, :] = 0.0
            mag[high:, :] = 0.0

        S_mod = mag * np.exp(1j * phase)
        out_signal = istft(S_mod, hop_length=hop_length, length=nsamples)
        out_chans.append(out_signal)

    out = np.column_stack(out_chans)

    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
