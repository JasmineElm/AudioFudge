"""DSP module for Sox Silence."""

import numpy as np

from .io import read_audio, write_audio


def sox_silence(in_path, out_path, threshold_db=-50.0, silence_sec=0.1):
    """
    Trims leading and trailing silence from the audio.
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)
    thresh = 10.0 ** (threshold_db * 0.05)

    frame_size = int(silence_sec * sr)
    if frame_size <= 0:
        frame_size = 1

    start_idx = 0
    for i in range(0, nsamples, frame_size):
        end = min(nsamples, i + frame_size)
        if np.max(np.abs(data[i:end])) >= thresh:
            start_idx = i
            break

    end_idx = nsamples
    for i in range(nsamples - frame_size, -1, -frame_size):
        start = max(0, i)
        if np.max(np.abs(data[start : i + frame_size])) >= thresh:
            end_idx = i + frame_size
            break

    start_idx = max(0, start_idx)
    end_idx = min(nsamples, end_idx)
    if start_idx >= end_idx:
        out_data = data[0:1]
    else:
        out_data = data[start_idx:end_idx]

    write_audio(out_path, out_data, sr)
