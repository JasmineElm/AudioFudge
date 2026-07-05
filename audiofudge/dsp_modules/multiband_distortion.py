"""DSP module for Multiband Distortion."""

import numpy as np
from scipy.signal import butter, lfilter

from .io import read_audio, write_audio
from .utils import normalize_audio


def multiband_distortion(
    in_path,
    out_path,
    freq1=150.0,
    freq2=2500.0,
    drive_low=1.0,
    drive_mid=1.0,
    drive_high=1.0,
    wet_dry=0.5,
    normalize=False,
):
    """
    Multiband saturator distortion. Splits the incoming audio into Low, Mid, and High
    frequency bands using crossover filters, shapes them with variable gain, and
    recombines them.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    f1 = float(freq1)
    f2 = float(freq2)
    nyquist = sr * 0.5
    f1 = max(20.0, min(f1, nyquist - 50.0))
    f2 = max(f1 + 20.0, min(f2, nyquist - 20.0))

    drv_l = float(drive_low)
    drv_m = float(drive_mid)
    drv_h = float(drive_high)
    wet = float(wet_dry)
    dry = 1.0 - wet

    b_l, a_l = butter(2, f1 / nyquist, btype="low")
    b_h, a_h = butter(2, f2 / nyquist, btype="high")
    b_m, a_m = butter(2, [f1 / nyquist, f2 / nyquist], btype="bandpass")

    out_data = np.zeros((nsamples, nchans), dtype=np.float64)

    for ch in range(nchans):
        ch_in = data[:, ch].astype(np.float64)

        low_band = lfilter(b_l, a_l, ch_in)
        mid_band = lfilter(b_m, a_m, ch_in)
        high_band = lfilter(b_h, a_h, ch_in)

        if abs(drv_l) > 1e-5:
            low_dist = np.tanh(low_band * drv_l)
        else:
            low_dist = low_band

        if abs(drv_m) > 1e-5:
            mid_dist = np.tanh(mid_band * drv_m)
        else:
            mid_dist = mid_band

        if abs(drv_h) > 1e-5:
            high_dist = np.tanh(high_band * drv_h)
        else:
            high_dist = high_band

        out_data[:, ch] = low_dist + mid_dist + high_dist

    final_out = np.zeros((nsamples, nchans), dtype=np.float64)
    for ch in range(nchans):
        final_out[:, ch] = data[:, ch] * dry + out_data[:, ch] * wet

    final_out = final_out.astype(np.float32)
    if normalize:
        final_out = normalize_audio(final_out)

    write_audio(out_path, final_out, sr)
