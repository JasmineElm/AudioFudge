"""DSP module for Mono2Stereo."""

import numpy as np

from .io import read_audio, write_audio


def mono2stereo(in_path, out_path):
    """
    Replicates a mono audio channel onto both left and right tracks of a stereo file.
    If the file is already stereo, copies it as-is.
    """
    data, sr = read_audio(in_path)
    if data.shape[1] == 1:
        stereo_data = np.column_stack([data[:, 0], data[:, 0]])
    else:
        stereo_data = data
    write_audio(out_path, stereo_data, sr)
