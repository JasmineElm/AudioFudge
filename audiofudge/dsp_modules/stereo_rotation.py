"""DSP module for Stereo Rotation."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def stereo_rotation(in_path, out_path, angle=0.0):
    """
    Rotates the stereo field by a given angle (in degrees).
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)

    if data.shape[1] == 1:
        # Replicate to stereo first
        L = data[:, 0]
        R = data[:, 0]
    else:
        L = data[:, 0]
        R = data[:, 1]

    angle_env = parse_envelope(angle, nsamples, default_val=0.0)

    # Convert degrees to radians
    angle_rad = np.radians(angle_env)

    cos_coef = np.cos(angle_rad)
    sin_coef = np.sin(angle_rad)

    out_L = L * cos_coef - R * sin_coef
    out_R = L * sin_coef + R * cos_coef

    out = np.column_stack((out_L, out_R))
    out = np.clip(out, -1.0, 1.0)

    write_audio(out_path, out, sr)
