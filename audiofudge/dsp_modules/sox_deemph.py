"""DSP module for Sox Deemph."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .sox_utils import _apply_biquad_block_rate


def sox_deemph(in_path, out_path):
    """
    sox: deemph
    CD pre-emphasis de-emphasis filter.
    """
    data, sr = read_audio(in_path)
    if sr == 44100:
        fc, q, gain = 5283.0, 0.4845, -9.477
    elif sr == 48000:
        fc, q, gain = 5356.0, 0.479, -9.62
    else:
        # Extrapolate for other sample rates based on SoX constants
        ratio = (sr - 44100) / (48000 - 44100)
        fc = 5283.0 + ratio * (5356.0 - 5283.0)
        q = 0.4845 + ratio * (0.479 - 0.4845)
        gain = -9.477 + ratio * (-9.62 - -9.477)

    nsamples = len(data)
    gain_env = parse_envelope(gain, nsamples, default_val=gain)
    freq_env = parse_envelope(fc, nsamples, default_val=fc)
    q_env = parse_envelope(q, nsamples, default_val=q)

    def get_coefs(f, sr):
        g_val = gain_env[0]
        q_val = q_env[0]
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
