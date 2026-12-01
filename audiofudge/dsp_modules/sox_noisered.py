"""DSP module for Sox Noisered."""

from pathlib import Path

import numpy as np
import scipy.signal

from .io import read_audio, write_audio


def sox_noisered(in_path, profile_path, out_path, amount=0.5):
    """
    Performs spectral subtraction noise reduction using the noise profile.
    """
    import json

    data, sr = read_audio(in_path)
    with Path(profile_path).open() as f:
        profile = json.load(f)

    nperseg = profile.get("nperseg", 1024)
    nchans = data.shape[1]

    out_channels = []
    for ch in range(nchans):
        prof_ch = ch if ch < len(profile["spectra"]) else 0
        noise_mag = np.array(profile["spectra"][prof_ch])

        f, _t, Zxx = scipy.signal.stft(data[:, ch], fs=sr, nperseg=nperseg)
        noise_mag_2d = noise_mag[:, np.newaxis]

        mag = np.abs(Zxx)
        mask = np.maximum(0.0, 1.0 - amount * noise_mag_2d / np.maximum(mag, 1e-10))
        Zxx_clean = Zxx * mask

        _, clean_x = scipy.signal.istft(Zxx_clean, fs=sr, nperseg=nperseg)
        if len(clean_x) < len(data):
            clean_x = np.pad(clean_x, (0, len(data) - len(clean_x)))
        else:
            clean_x = clean_x[: len(data)]
        out_channels.append(clean_x)

    out_data = np.stack(out_channels, axis=1)
    write_audio(out_path, out_data, sr)
