"""DSP module for Stereo Width."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def stereo_width(in_path, out_path, width=1.0):
    """
    Adjusts the stereo width of an audio file using Mid/Side decomposition.
    width = 0.0: Mono
    width = 1.0: Original stereo
    width > 1.0: Expanded stereo width
    """
    data, sr = read_audio(in_path)
    if data.shape[1] == 1:
        # Replicate to stereo first
        L = data[:, 0]
        R = data[:, 0]
    else:
        L = data[:, 0]
        R = data[:, 1]

    M = 0.5 * (L + R)
    S = 0.5 * (L - R)
    # Parse width parameter window envelope
    width_env = parse_envelope(width, len(M), default_val=1.0)

    # Scale Side channel sample-by-sample
    S_new = S * width_env

    # Reconstruct L/R
    L_new = M + S_new
    R_new = M - S_new

    out_data = np.column_stack([L_new, R_new])

    # Normalize if clipping
    max_val = np.max(np.abs(out_data))
    if max_val > 1.0:
        out_data /= max_val

    write_audio(out_path, out_data, sr)
