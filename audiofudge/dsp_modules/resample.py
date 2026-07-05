"""DSP module for Resample."""

import numpy as np
import scipy.signal

from .io import read_audio


def resample(in_path, out_path, target_sr=44100, bit_depth=None):
    """
    Resamples the audio file to a new target sample rate (using scipy.signal.resample) and/or converts its bit depth.
    """

    data, sr = read_audio(in_path)

    # Perform actual resampling if target_sr is different from input sample rate
    if target_sr is not None and target_sr != sr:
        num_samples = int(round(len(data) * target_sr / sr))
        if num_samples > 0:
            data = scipy.signal.resample(data, num_samples, axis=0).astype(np.float32)
        sr = target_sr

    from .io import write_audio

    out_subtype = None
    if bit_depth is not None:
        out_subtype = {8: "PCM_U8", 16: "PCM_16", 24: "PCM_24", 32: "FLOAT"}.get(
            int(bit_depth), "FLOAT"
        )

    write_audio(out_path, data, sr, subtype=out_subtype)
