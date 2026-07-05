"""DSP module for Sox Overdrive."""

import numpy as np
import scipy.signal

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def sox_overdrive(in_path, out_path, gain_db=20.0, colour=20.0):
    """
    sox: overdrive
    Cubic soft-clipping distortion.
    """

    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    gain_env = parse_envelope(gain_db, nsamples, default_val=20.0)
    colour_env = parse_envelope(colour, nsamples, default_val=20.0)

    gain_linear = 10.0 ** (gain_env / 20.0)
    c_val = colour_env / 200.0

    out_data = np.zeros_like(data)
    for ch in range(nchans):
        d0 = data[:, ch]
        d = d0 * gain_linear + c_val

        d_shaped = np.zeros_like(d)
        mask_neg = d < -1.0
        mask_pos = d > 1.0
        mask_mid = ~(mask_neg | mask_pos)

        d_shaped[mask_neg] = -2.0 / 3.0
        d_shaped[mask_pos] = 2.0 / 3.0
        d_shaped[mask_mid] = d[mask_mid] - (d[mask_mid] ** 3) / 3.0

        # DC blocking highpass filter
        last_out = scipy.signal.lfilter([1.0, -1.0], [1.0, -0.995], d_shaped)
        out_data[:, ch] = d0 * 0.5 + last_out * 0.75

    write_audio(out_path, out_data, sr)
