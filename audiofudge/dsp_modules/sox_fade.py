"""DSP module for Sox Fade."""

import numpy as np

from .io import read_audio, write_audio


def sox_fade(in_path, out_path, fade_in_sec=0.0, fade_out_sec=0.0, fade_type="linear"):
    """
    Applies linear or cosine fade-in/fade-out envelopes to the audio file.
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)

    fade_in_samples = min(nsamples, int(fade_in_sec * sr))
    fade_out_samples = min(nsamples, int(fade_out_sec * sr))

    if fade_in_samples > 0:
        if fade_type.lower() == "cosine":
            t = np.linspace(np.pi, 2 * np.pi, fade_in_samples)
            in_curve = (np.cos(t) + 1.0) / 2.0
        else:
            in_curve = np.linspace(0.0, 1.0, fade_in_samples)
        data[:fade_in_samples] *= in_curve[:, np.newaxis]

    if fade_out_samples > 0:
        if fade_type.lower() == "cosine":
            t = np.linspace(0.0, np.pi, fade_out_samples)
            out_curve = (np.cos(t) + 1.0) / 2.0
        else:
            out_curve = np.linspace(1.0, 0.0, fade_out_samples)
        data[nsamples - fade_out_samples :] *= out_curve[:, np.newaxis]

    write_audio(out_path, data, sr)
