"""DSP module for Sox Pad."""

import numpy as np

from .io import read_audio, write_audio


def sox_pad(in_path, out_path, start_sec=0.0, end_sec=0.0):
    """
    Prepends and appends silent samples to the audio.
    """
    data, sr = read_audio(in_path)
    start_samples = int(start_sec * sr)
    end_samples = int(end_sec * sr)
    nchans = data.shape[1]

    pads = []
    if start_samples > 0:
        pads.append(np.zeros((start_samples, nchans), dtype=data.dtype))
    pads.append(data)
    if end_samples > 0:
        pads.append(np.zeros((end_samples, nchans), dtype=data.dtype))

    out_data = np.concatenate(pads, axis=0)
    write_audio(out_path, out_data, sr)
