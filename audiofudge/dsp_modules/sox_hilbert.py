"""DSP module for Sox Hilbert."""

import numpy as np
import scipy.signal

from .io import read_audio, write_audio


def sox_hilbert(in_path, out_path):
    """
    sox: hilbert
    Apply a 90-degree phase shift Hilbert transform.
    """

    data, sr = read_audio(in_path)
    analytic = scipy.signal.hilbert(data, axis=0)
    out_data = np.imag(analytic).astype(np.float32)
    write_audio(out_path, out_data, sr)
