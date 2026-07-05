"""DSP module for Sox Tremolo."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def sox_tremolo(in_path, out_path, speed=5.0, depth=40.0):
    """
    sox: tremolo
    Low-frequency amplitude modulation.
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)

    speed_env = parse_envelope(speed, nsamples, default_val=5.0)
    depth_env = parse_envelope(depth, nsamples, default_val=40.0) / 100.0

    phase = 2.0 * np.pi * np.cumsum(speed_env) / sr
    lfo = np.sin(phase)

    mod = 1.0 - depth_env * (1.0 - lfo)
    out_data = data * mod[:, np.newaxis]
    write_audio(out_path, out_data, sr)
