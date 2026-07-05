"""DSP module for Matrix."""

import numpy as np

from .io import read_audio, write_audio


def matrix_mixer(
    in_path, out_path, direction="lr2ms", mid_gain_db=0.0, side_gain_db=0.0
):
    """
    Encodes or decodes stereo Left/Right <-> Mid/Side.
    """
    data, sr = read_audio(in_path)
    if data.shape[1] == 1:
        data = np.column_stack([data, data])

    mid_gain = 10.0 ** (mid_gain_db * 0.05)
    side_gain = 10.0 ** (side_gain_db * 0.05)

    ch1 = data[:, 0]
    ch2 = data[:, 1]

    if direction == "lr2ms":
        out_mid = (ch1 + ch2) * mid_gain * 0.5
        out_side = (ch1 - ch2) * side_gain * 0.5
        out = np.column_stack([out_mid, out_side])
    else:
        out_l = (ch1 * mid_gain) + (ch2 * side_gain)
        out_r = (ch1 * mid_gain) - (ch2 * side_gain)
        out = np.column_stack([out_l, out_r])

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)


# -----------------------------------------------------------------------------
# 11. Modulated Feedback Delay
# -----------------------------------------------------------------------------
