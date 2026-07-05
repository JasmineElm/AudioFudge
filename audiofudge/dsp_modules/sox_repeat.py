"""DSP module for Sox Repeat."""

import numpy as np

from .io import read_audio, write_audio


def sox_repeat(in_path, out_path, count=1):
    """
    Concatenates the audio file with itself count times (original + count playbacks).
    """
    data, sr = read_audio(in_path)
    total_count = int(count) + 1
    out_data = np.concatenate([data] * total_count, axis=0)
    write_audio(out_path, out_data, sr)
