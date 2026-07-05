"""DSP module for Compressor."""

import math

import numpy as np

from .io import read_audio, write_audio
from .utils import normalize_audio


def compressor(
    in_path,
    out_path,
    threshold=-20.0,
    ratio=4.0,
    attack_ms=20.0,
    release_ms=100.0,
    knee_width=6.0,
    makeup_gain=0.0,
    normalize=False,
):
    """
    Dynamic range compressor with adjustable threshold, ratio, attack, release,
    knee width, and output makeup gain.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    thresh = float(threshold)
    r_val = float(ratio)
    att_sec = float(attack_ms) * 0.001
    rel_sec = float(release_ms) * 0.001
    knee = float(knee_width)
    makeup = 10.0 ** (float(makeup_gain) / 20.0)

    att_coef = math.exp(-1.0 / (att_sec * sr))
    rel_coef = math.exp(-1.0 / (rel_sec * sr))

    out_data = np.zeros((nsamples, nchans), dtype=np.float64)

    for ch in range(nchans):
        ch_in = data[:, ch].astype(np.float64)
        ch_out = np.zeros(nsamples, dtype=np.float64)

        env = 0.0
        for n in range(nsamples):
            x = ch_in[n]
            rect = abs(x)

            if rect > env:
                env = att_coef * env + (1.0 - att_coef) * rect
            else:
                env = rel_coef * env + (1.0 - rel_coef) * rect

            if env > 1e-8:
                env_db = 20.0 * math.log10(env)
            else:
                env_db = -160.0

            gain_db = 0.0
            if env_db < thresh - knee * 0.5:
                gain_db = 0.0
            elif env_db > thresh + knee * 0.5:
                gain_db = (1.0 / r_val - 1.0) * (env_db - thresh)
            else:
                diff = env_db - thresh + knee * 0.5
                gain_db = (1.0 / r_val - 1.0) * (diff**2) / (2.0 * knee)

            g_linear = 10.0 ** (gain_db / 20.0)
            ch_out[n] = x * g_linear * makeup

        out_data[:, ch] = ch_out

    out_data = out_data.astype(np.float32)
    if normalize:
        out_data = normalize_audio(out_data)

    write_audio(out_path, out_data, sr)
