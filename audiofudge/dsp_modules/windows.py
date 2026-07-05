"""DSP module for Windows."""

import numpy as np


def bessel_i0(x):
    """
    Bessel I0 function implementation exactly matching the C implementation `ino`.
    """
    y = x / 2.0
    t = 1e-08
    e = 1.0
    de = 1.0
    for i in range(1, 26):
        de = de * y / i
        sde = de * de
        e += sde
        if e * t > sde:
            break
    return e


def get_window(window_type, size):
    """
    Returns a window of the specified type and size, matching SoundHack definitions.
    """
    w_type = window_type.upper()
    window = np.zeros(size, dtype=np.float32)

    if w_type == "HAMMING":
        a, b = 0.54, 0.46
        for i in range(size):
            window[i] = a - b * np.cos(2.0 * np.pi * i / (size - 1))

    elif w_type == "VONHANN":
        # SoundHack-specific coefficients for Von Hann
        a, b = 0.50, 0.40
        for i in range(size):
            window[i] = a - b * np.cos(2.0 * np.pi * i / (size - 1))

    elif w_type == "RAMP":
        for i in range(size):
            window[i] = 1.0 - (i / size)

    elif w_type == "RECTANGLE":
        window[:] = 1.0

    elif w_type == "SINC":
        half_size = size / 2.0
        for i in range(size):
            if half_size == float(i):
                window[i] = 1.0
            else:
                diff = i - half_size
                window[i] = size * (
                    np.sin(np.pi * diff / half_size) / (2.0 * np.pi * diff)
                )

    elif w_type == "KAISER":
        # Even size only in C code, but let's make it robust
        half_size = size // 2
        bes = bessel_i0(6.8)
        xind = float(size - 1) * float(size - 1)

        for i in range(half_size):
            floati = float(i)
            floati_sq = 4.0 * floati * floati
            val = np.sqrt(max(0.0, 1.0 - floati_sq / xind))

            w_val = bessel_i0(6.8 * val) / bes

            # mirror to both halves
            if half_size + i < size:
                window[half_size + i] = w_val
            if half_size - i >= 0:
                window[half_size - i] = w_val

        window[0] = 0.0
        window[-1] = 0.0

    elif w_type == "TRIANGLE":
        up = True
        tmp_float = 0.0
        for i in range(size):
            window[i] = 2.0 * tmp_float
            if up:
                tmp_float += 1.0 / size
                if tmp_float > 0.5:
                    tmp_float = 1.0 - tmp_float
                    up = False
            else:
                tmp_float -= 1.0 / size

    else:
        raise ValueError(f"Unknown window type: {window_type}")

    return window
