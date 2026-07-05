"""DSP module for Sox Contrast."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def sox_contrast(in_path, out_path, contrast=75.0):
    """
    sox: contrast
    Dynamic contrast phase shaper.
    Supports time-varying contrast envelopes.
    """
    data, sr = read_audio(in_path)
    contrast_env = parse_envelope(contrast, len(data), default_val=75.0)
    c_val = contrast_env[:, np.newaxis] / 750.0
    d = data * (np.pi / 2.0)
    out_data = np.sin(d + c_val * np.sin(4.0 * d))

    out_data = np.clip(out_data, -1.0, 1.0)
    write_audio(out_path, out_data, sr)
