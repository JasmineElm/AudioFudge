"""DSP module for Sox Treble."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .sox_utils import _apply_biquad_block_rate


def sox_treble(in_path, out_path, gain_db=0.0, frequency=3000.0, q=0.5):
    """
    sox: treble
    A 2nd-order high-shelf filter.
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)

    gain_env = parse_envelope(gain_db, nsamples, default_val=0.0)
    freq_env = parse_envelope(frequency, nsamples, default_val=3000.0)
    q_env = parse_envelope(q, nsamples, default_val=0.5)

    def get_coefs(f, sr):
        f = np.clip(f, 10.0, sr / 2.0 - 50.0)
        g_val = gain_env[0]
        q_val = max(0.1, q_env[0])
        A = 10.0 ** (g_val / 40.0)
        omega = 2.0 * np.pi * f / sr
        alpha = np.sin(omega) / (2.0 * q_val)

        b0 = A * ((A + 1.0) + (A - 1.0) * np.cos(omega) + 2.0 * np.sqrt(A) * alpha)
        b1 = -2.0 * A * ((A - 1.0) + (A + 1.0) * np.cos(omega))
        b2 = A * ((A + 1.0) + (A - 1.0) * np.cos(omega) - 2.0 * np.sqrt(A) * alpha)
        a0 = (A + 1.0) - (A - 1.0) * np.cos(omega) + 2.0 * np.sqrt(A) * alpha
        a1 = 2.0 * ((A - 1.0) - (A + 1.0) * np.cos(omega))
        a2 = (A + 1.0) - (A - 1.0) * np.cos(omega) - 2.0 * np.sqrt(A) * alpha

        return np.array([b0, b1, b2]) / a0, np.array([a0, a1, a2]) / a0

    out_data = _apply_biquad_block_rate(data, sr, get_coefs, freq_env)
    write_audio(out_path, out_data, sr)
