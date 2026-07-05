"""DSP module for Amplitude."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .sox_utils import _make_loudness_filter
from .utils import normalize_audio


def amplitude(
    in_path,
    out_path,
    gain_db=0.0,
    normalize=False,
    loudness=False,
    reference_level=65.0,
):
    """
    Adjusts the volume of an audio file in dB (float/envelope), with optional peak normalization.
    If loudness is True, equal-loudness curve filtering is applied matching the gain drop.
    """
    data, sr = read_audio(in_path)

    if len(data) == 0:
        write_audio(out_path, data, sr)
        return

    if loudness and gain_db != 0.0:
        g_val = gain_db
        if not isinstance(g_val, (int, float)):
            g_env = parse_envelope(gain_db, len(data), default_val=0.0)
            g_val = float(g_env[0])

        h = _make_loudness_filter(2047, reference_level, g_val, sr)
        import scipy.signal

        out_data = np.zeros_like(data)
        for ch in range(data.shape[1]):
            out_data[:, ch] = scipy.signal.fftconvolve(data[:, ch], h, mode="same")
        data = out_data
    else:
        gain_env = parse_envelope(gain_db, len(data), default_val=0.0)
        gain_linear = 10.0 ** (gain_env * 0.05)
        data = data * gain_linear[:, np.newaxis]

    if normalize:
        data = normalize_audio(data)

    write_audio(out_path, data, sr)
