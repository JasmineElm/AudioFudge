"""DSP module for Chebyshev."""

import numpy as np

from .io import read_audio, write_audio


def hermite_interpolate(x, y0, y1, y2, y3):
    """
    4-point, 3rd-order Hermite spline interpolation.
    x: fractional distance between y1 and y2.
    """
    c0, c1 = y1, 0.5 * (y2 - y0)
    y0my1 = y0 - y1
    c3 = (y1 - y2) + 0.5 * (y3 - y0my1 - y2)
    c2 = y0my1 + c1 - c3
    return ((c3 * x + c2) * x + c1) * x + c0


def _get_chebyshev_gains(harmonics_db):
    harmonics_db = list(harmonics_db) if harmonics_db else [0.0] + [-60.0] * 5
    while len(harmonics_db) < 6:
        harmonics_db.append(-60.0)

    db_lin = [10.0 ** (db * 0.05) if db > -60.0 else 0.0 for db in harmonics_db[:6]]
    gains = [10.0 ** (val * 3.0 - 3.0) if val > 0.0 else 0.0 for val in db_lin]
    gain_scale = 1.0 / sum(gains) if sum(gains) > 0.0 else 0.0

    return gains, gain_scale


def _compute_chebyshev_polys(x):
    square = x * x
    poly1 = x
    poly2 = 2.0 * square - 1.0
    poly3 = (4.0 * square - 3.0) * x
    poly4 = (8.0 * square - 8.0) * square + 1.0
    poly5 = ((16.0 * square - 20.0) * square + 5.0) * x
    poly7 = (((64.0 * square - 112.0) * square + 56.0) * square - 7.0) * x
    return poly1, poly2, poly3, poly4, poly5, poly7


def chebyshev(in_path, out_path, harmonics_db=None, makeup_db=0.0):
    data, sr = read_audio(in_path)

    gains, gain_scale = _get_chebyshev_gains(harmonics_db)
    g1, g2, g3, g4, g5, g7 = gains

    poly1, poly2, poly3, poly4, poly5, poly7 = _compute_chebyshev_polys(data)

    out = (
        g1 * poly1 + g2 * poly2 + g3 * poly3 + g4 * poly4 + g5 * poly5 + g7 * poly7
    ) * gain_scale
    out *= 10.0 ** (makeup_db * 0.05)

    write_audio(out_path, np.clip(out, -1.0, 1.0), sr)
