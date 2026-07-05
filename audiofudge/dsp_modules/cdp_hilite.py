"""DSP module for CDP Hilite."""

import numpy as np

from .io import read_audio, write_audio
from .librosa_mock import istft, stft
from .utils import normalize_audio


def cdp_hilite(
    in_path: str,
    out_path: str,
    mode: str = "trace",
    num_tracks: int = 10,
    fft_size: int = 2048,
) -> None:
    """
    Spectral highlighting. Analyzes the spectrum over time and leaves only a specific
    number of the loudest frequency tracks, filtering out everything else.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The hilite mode (currently only 'trace' is supported).
        num_tracks: Number of loudest frequency bins to retain per frame.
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

        num_bins, num_frames = mag.shape
        mag_filtered = np.zeros_like(mag)

        if mode == "trace":
            # For each frame, find the top `num_tracks` bins and zero the rest.
            for frame_idx in range(num_frames):
                frame_mag = mag[:, frame_idx]

                # Get indices of the top N magnitudes
                # Using argpartition is faster than full sort
                k = min(num_tracks, num_bins)
                if k > 0:
                    top_indices = np.argpartition(frame_mag, -k)[-k:]
                    mag_filtered[top_indices, frame_idx] = frame_mag[top_indices]

        S_mod = mag_filtered * np.exp(1j * phase)
        out_signal = istft(S_mod, hop_length=hop_length, length=nsamples)
        out_chans.append(out_signal)

    out = np.column_stack(out_chans)

    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
