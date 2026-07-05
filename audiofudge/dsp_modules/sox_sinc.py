"""DSP module for Sox Sinc."""

import numpy as np
import scipy.signal

from .io import read_audio, write_audio


def sox_sinc(in_path, out_path, cutoff_l=None, cutoff_h=None, num_taps=127):
    """
    Designs and applies a windowed-sinc FIR bandpass, lowpass, or highpass filter.
    """
    taps = int(num_taps)
    if taps % 2 == 0:
        taps += 1

    data, sr = read_audio(in_path)
    nyq = sr / 2.0

    c_l = (
        float(cutoff_l)
        if (
            cutoff_l is not None
            and str(cutoff_l).strip() != ""
            and float(cutoff_l) > 0.0
        )
        else None
    )
    c_h = (
        float(cutoff_h)
        if (
            cutoff_h is not None
            and str(cutoff_h).strip() != ""
            and float(cutoff_h) > 0.0
        )
        else None
    )

    if c_l is not None and c_h is not None:
        if c_l > c_h:
            c_l, c_h = c_h, c_l
        h = scipy.signal.firwin(taps, [c_l / nyq, c_h / nyq], pass_zero="bandpass")
    elif c_l is not None:
        h = scipy.signal.firwin(taps, c_l / nyq, pass_zero="lowpass")
    elif c_h is not None:
        h = scipy.signal.firwin(taps, c_h / nyq, pass_zero="highpass")
    else:
        write_audio(out_path, data, sr)
        return

    out_channels = []
    for ch in range(data.shape[1]):
        filtered = scipy.signal.lfilter(h, 1, data[:, ch])
        out_channels.append(filtered)

    out_data = np.stack(out_channels, axis=1)
    write_audio(out_path, out_data, sr)
