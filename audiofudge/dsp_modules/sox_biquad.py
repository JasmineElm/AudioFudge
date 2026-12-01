"""DSP module for Sox Biquad."""

import numpy as np
import scipy.signal

from .io import read_audio, write_audio


def sox_biquad(in_path, out_path, b0=1.0, b1=0.0, b2=0.0, a0=1.0, a1=0.0, a2=0.0):
    """
    sox: biquad
    Arbitrary biquad filter.
    """

    data, sr = read_audio(in_path)
    _nsamples, nchans = data.shape

    b = np.array([b0, b1, b2]) / a0
    a = np.array([a0, a1, a2]) / a0

    out_data = np.zeros_like(data)
    for ch in range(nchans):
        out_data[:, ch] = scipy.signal.lfilter(b, a, data[:, ch])
    write_audio(out_path, out_data, sr)
