"""DSP module for Sox Mcompand."""

import numpy as np
import scipy.signal

from .compand import _apply_compand
from .io import read_audio, write_audio


def sox_mcompand(
    in_path,
    out_path,
    crossover1=150.0,
    crossover2=3000.0,
    low_ratio=1.0,
    low_thresh=-40.0,
    mid_ratio=1.0,
    mid_thresh=-40.0,
    high_ratio=1.0,
    high_thresh=-40.0,
):
    """
    sox: mcompand
    A 3-band multiband compander.
    """
    data, sr = read_audio(in_path)
    _nsamples, nchans = data.shape

    # Clamp parameters to safe values based on the sample rate
    nyquist = max(100.0, (float(sr) * 0.5) - 10.0)
    max_c1 = max(40.0, min(2000.0, nyquist * 0.45))
    crossover1 = min(max(float(crossover1), 20.0), max_c1)

    max_c2 = max(crossover1 + 20.0, min(8000.0, nyquist * 0.9))
    crossover2 = min(max(float(crossover2), crossover1 + 20.0), max_c2)

    low_ratio = min(max(float(low_ratio), 0.1), 8.0)
    mid_ratio = min(max(float(mid_ratio), 0.1), 8.0)
    high_ratio = min(max(float(high_ratio), 0.1), 8.0)

    low_thresh = min(max(float(low_thresh), -90.0), -3.0)
    mid_thresh = min(max(float(mid_thresh), -90.0), -3.0)
    high_thresh = min(max(float(high_thresh), -90.0), -3.0)

    import typing

    b_lp1, a_lp1 = typing.cast(
        typing.Tuple[np.ndarray, np.ndarray],
        scipy.signal.butter(2, crossover1 / (sr / 2.0), btype="low", output="ba"),
    )
    b_hp1, a_hp1 = typing.cast(
        typing.Tuple[np.ndarray, np.ndarray],
        scipy.signal.butter(2, crossover1 / (sr / 2.0), btype="high", output="ba"),
    )
    b_lp2, a_lp2 = typing.cast(
        typing.Tuple[np.ndarray, np.ndarray],
        scipy.signal.butter(2, crossover2 / (sr / 2.0), btype="low", output="ba"),
    )
    b_hp2, a_hp2 = typing.cast(
        typing.Tuple[np.ndarray, np.ndarray],
        scipy.signal.butter(2, crossover2 / (sr / 2.0), btype="high", output="ba"),
    )

    low_band = np.zeros_like(data)
    mid_band = np.zeros_like(data)
    high_band = np.zeros_like(data)

    for ch in range(nchans):
        x = data[:, ch]
        low_band[:, ch] = scipy.signal.lfilter(b_lp1, a_lp1, x)
        hp1_part = scipy.signal.lfilter(b_hp1, a_hp1, x)
        mid_band[:, ch] = scipy.signal.lfilter(b_lp2, a_lp2, hp1_part)
        high_band[:, ch] = scipy.signal.lfilter(b_hp2, a_hp2, hp1_part)

    comp_low = _apply_compand(low_band, sr, ratio=low_ratio, threshold_db=low_thresh)
    comp_mid = _apply_compand(mid_band, sr, ratio=mid_ratio, threshold_db=mid_thresh)
    comp_high = _apply_compand(
        high_band, sr, ratio=high_ratio, threshold_db=high_thresh
    )

    out_data = comp_low + comp_mid + comp_high
    out_data = np.clip(out_data, -1.0, 1.0)
    write_audio(out_path, out_data, sr)
