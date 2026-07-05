"""DSP module for Stereo2Mono."""

import numpy as np

from .io import read_audio, write_audio


def stereo2mono(in_path, out_path, mode="L+R"):
    """
    Converts stereo audio to mono based on the chosen mode:
    mode = "L": Left channel only
    mode = "R": Right channel only
    mode = "L+R": Average of Left and Right channels
    """
    data, sr = read_audio(in_path)
    if data.shape[1] == 1:
        # Already mono, just write out
        write_audio(out_path, data, sr)
        return

    mode = mode.upper()
    if mode == "L":
        mono = data[:, 0]
    elif mode == "R":
        mono = data[:, 1]
    else:  # "L+R"
        mono = 0.5 * (data[:, 0] + data[:, 1])

    # Reshape mono to (nsamples, 1) for write_audio
    mono = mono[:, np.newaxis]
    write_audio(out_path, mono, sr)
