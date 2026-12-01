"""DSP module for Sox Chorus."""

import numpy as np

from .io import read_audio, write_audio


def sox_chorus(in_path, out_path, delay_ms=15.0, depth_ms=3.0, speed=0.5):
    """
    sox: chorus
    Multi-tap modulated delay chorus.
    """
    data, sr = read_audio(in_path)
    nsamples, _nchans = data.shape

    d1_samples = (delay_ms / 1000.0) * sr
    depth1_samples = (depth_ms / 1000.0) * sr
    phase1 = 2.0 * np.pi * speed * np.arange(nsamples) / sr
    mod_d1 = d1_samples + depth1_samples * np.sin(phase1)

    d2_samples = ((delay_ms + 10.0) / 1000.0) * sr
    depth2_samples = ((depth_ms + 1.0) / 1000.0) * sr
    phase2 = 2.0 * np.pi * (speed * 1.3) * np.arange(nsamples) / sr + np.pi / 2.0
    mod_d2 = d2_samples + depth2_samples * np.sin(phase2)

    out_data = data.copy()

    for mod_d in [mod_d1, mod_d2]:
        read_indices = np.arange(nsamples) - mod_d
        read_indices = np.clip(read_indices, 0, nsamples - 1)

        idx_floor = read_indices.astype(int)
        frac = (read_indices - idx_floor)[:, np.newaxis]

        delayed = (1.0 - frac) * data[idx_floor, :]
        next_idx = np.clip(idx_floor + 1, 0, nsamples - 1)
        delayed += frac * data[next_idx, :]

        out_data += 0.5 * delayed

    write_audio(out_path, out_data, sr)
