"""DSP module for Io."""

from pathlib import Path

import numpy as np
import soundfile as sf


def read_audio(path):
    """
    Reads audio file and returns data (samples, channels) and sample rate.
    Converts to float32 and ensures 2D array shape (samples, channels).
    """
    data, sr = sf.read(path, dtype="float32")
    if data.ndim == 1:
        data = data[:, np.newaxis]
    return data, sr


def write_audio(path, data, sr, subtype=None):
    """
    Writes float32 audio data to path with specified sample rate.
    """
    target = Path(path)
    target.resolve().parent.mkdir(parents=True, exist_ok=True)
    ext = target.suffix.lower()

    if ext in (".aiff", ".aif"):
        sf.write(path, data, sr, subtype=subtype or "FLOAT", format="AIFF")
    elif ext == ".wav":
        sf.write(path, data, sr, subtype=subtype or "FLOAT", format="WAV")
    else:
        if subtype is not None:
            sf.write(path, data, sr, subtype=subtype)
        else:
            sf.write(path, data, sr)
