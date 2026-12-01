"""DSP module for Sox Riaa."""

import numpy as np

from .io import read_audio, write_audio


def sox_riaa(in_path, out_path):
    """
    sox: riaa
    RIAA record playback EQ curve.
    """

    data, sr = read_audio(in_path)
    _nsamples, nchans = data.shape

    x_sr = [44100, 48000, 88200, 96000, 192000]
    z0_vals = [-0.2014898, -0.1766069, -0.1168735, -0.1141486, -0.1040610965]
    z1_vals = [0.9233820, 0.9321590, 0.9648312, 0.9676817, 0.9837523263]
    p0_vals = [0.7083149, 0.7396325, 0.8590646, 0.8699137, 0.9328992971]
    p1_vals = [0.9924091, 0.9931330, 0.9964002, 0.9966946, 0.9983633125]

    import scipy.interpolate

    f_z0 = scipy.interpolate.interp1d(x_sr, z0_vals, fill_value="extrapolate")
    f_z1 = scipy.interpolate.interp1d(x_sr, z1_vals, fill_value="extrapolate")
    f_p0 = scipy.interpolate.interp1d(x_sr, p0_vals, fill_value="extrapolate")
    f_p1 = scipy.interpolate.interp1d(x_sr, p1_vals, fill_value="extrapolate")

    zeros = [float(f_z0(sr)), float(f_z1(sr))]
    poles = [float(f_p0(sr)), float(f_p1(sr))]

    b = np.array([1.0, -(zeros[0] + zeros[1]), zeros[0] * zeros[1]])
    a = np.array([1.0, -(poles[0] + poles[1]), poles[0] * poles[1]])

    # Normalise to 0dB at 1kHz
    y_angle = 2.0 * np.pi * 1000.0 / sr
    b_re = b[0] + b[1] * np.cos(-y_angle) + b[2] * np.cos(-2.0 * y_angle)
    a_re = a[0] + a[1] * np.cos(-y_angle) + a[2] * np.cos(-2.0 * y_angle)
    b_im = b[1] * np.sin(-y_angle) + b[2] * np.sin(-2.0 * y_angle)
    a_im = a[1] * np.sin(-y_angle) + a[2] * np.sin(-2.0 * y_angle)
    g = 1.0 / np.sqrt((b_re**2 + b_im**2) / (a_re**2 + a_im**2))
    b *= g

    out_data = np.zeros_like(data)
    for ch in range(nchans):
        out_data[:, ch] = scipy.signal.lfilter(b, a, data[:, ch])
    write_audio(out_path, out_data, sr)
