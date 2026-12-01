"""DSP module for Sox Noiseprof."""

from pathlib import Path

import numpy as np
import scipy.signal

from .io import read_audio


def sox_noiseprof(in_path, profile_path):
    """
    Computes the mean magnitude spectrum of the input noise segment and writes it to a JSON profile file.
    """
    import json

    data, sr = read_audio(in_path)
    nchans = data.shape[1]
    nperseg = 1024
    profile_data = {"sr": sr, "nchans": nchans, "nperseg": nperseg, "spectra": []}
    for ch in range(nchans):
        _freqs, _t, Zxx = scipy.signal.stft(data[:, ch], fs=sr, nperseg=nperseg)
        mean_mag = np.mean(np.abs(Zxx), axis=1).tolist()
        profile_data["spectra"].append(mean_mag)

    with Path(profile_path).open("w") as f:
        json.dump(profile_data, f)
