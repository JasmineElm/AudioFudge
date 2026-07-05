"""DSP module for Sox Highpass."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .sox_utils import _apply_biquad_block_rate


def sox_highpass(in_path, out_path, frequency=1000.0, q=0.707):
    """
    sox: highpass
    A 2nd-order highpass filter.
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)

    freq_env = parse_envelope(frequency, nsamples, default_val=1000.0)
    q_env = parse_envelope(q, nsamples, default_val=0.707)

    def get_coefs(f, sr):
        f = np.clip(f, 10.0, sr / 2.0 - 50.0)
        q_val = max(0.1, q_env[0])
        omega = 2.0 * np.pi * f / sr
        alpha = np.sin(omega) / (2.0 * q_val)

        b0 = (1.0 + np.cos(omega)) / 2.0
        b1 = -(1.0 + np.cos(omega))
        b2 = (1.0 + np.cos(omega)) / 2.0
        a0 = 1.0 + alpha
        a1 = -2.0 * np.cos(omega)
        a2 = 1.0 - alpha

        return np.array([b0, b1, b2]) / a0, np.array([a0, a1, a2]) / a0

    out_data = _apply_biquad_block_rate(data, sr, get_coefs, freq_env)
    write_audio(out_path, out_data, sr)
