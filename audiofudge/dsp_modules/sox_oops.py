"""DSP module for Sox Oops."""

import numpy as np

from .io import read_audio, write_audio


def sox_oops(in_path, out_path):
    """
    Out-of-phase stereo effect (subtracts channels to isolate out-of-phase signals and remove centered vocals).
    """
    data, sr = read_audio(in_path)
    if data.shape[1] < 2:
        write_audio(out_path, data, sr)
        return

    oops = (data[:, 0] - data[:, 1]) / 2.0
    out_data = np.stack([oops, oops], axis=1)
    write_audio(out_path, out_data, sr)
