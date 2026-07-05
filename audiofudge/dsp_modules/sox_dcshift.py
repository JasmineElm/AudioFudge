"""DSP module for Sox Dcshift."""

import numpy as np

from .io import read_audio, write_audio


def sox_dcshift(in_path, out_path, shift=0.0, limiter_gain=None):
    """
    sox: dcshift
    Apply a DC offset shift.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    if limiter_gain is None or limiter_gain <= 0.0:
        out_data = data + shift
    else:
        out_data = np.zeros_like(data)
        thresh = 1.0 - (abs(shift) - limiter_gain)
        for ch in range(nchans):
            for n in range(nsamples):
                val = data[n, ch]
                if val > thresh and shift > 0:
                    out_data[n, ch] = (
                        (val - thresh) * limiter_gain / (1.0 - thresh) + thresh + shift
                    )
                elif val < -thresh and shift < 0:
                    out_data[n, ch] = (
                        (val + thresh) * limiter_gain / (1.0 - thresh) - thresh + shift
                    )
                else:
                    out_data[n, ch] = val + shift

    out_data = np.clip(out_data, -1.0, 1.0)
    write_audio(out_path, out_data, sr)
