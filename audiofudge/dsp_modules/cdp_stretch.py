"""DSP module for CDP Stretch."""

import numpy as np

from .io import read_audio, write_audio
from .utils import normalize_audio


def cdp_stretch(
    in_path: str,
    out_path: str,
    mode: str = "time",
    stretch_factor: float = 2.0,
    grain_size_ms: float = 50.0,
) -> None:
    """
    Stretches the audio in the time domain using a granular synthesis approach.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The stretch mode (currently only 'time' is supported).
        stretch_factor: Time stretch multiplier (e.g., 2.0 = twice as long).
        grain_size_ms: Grain size in milliseconds.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    grain_size = int(max(1, (grain_size_ms / 1000.0) * sr))
    overlap = int(grain_size * 0.5)
    in_hop = grain_size - overlap

    out_hop = int(in_hop * stretch_factor)
    if out_hop < 1:
        out_hop = 1

    out_length = int(nsamples * stretch_factor)
    window = np.hanning(grain_size)

    out_chans = []

    for ch in range(num_chans):
        x = data[:, ch]

        out_signal = np.zeros(out_length + grain_size * 2)

        in_idx = 0
        out_idx = 0

        while in_idx < nsamples - grain_size:
            grain = x[in_idx : in_idx + grain_size] * window

            max_idx = min(out_idx + grain_size, len(out_signal))
            write_len = max_idx - out_idx

            out_signal[out_idx:max_idx] += grain[:write_len]

            in_idx += in_hop
            out_idx += out_hop

        out_chans.append(out_signal[:out_length])

    out = np.column_stack(out_chans)

    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
