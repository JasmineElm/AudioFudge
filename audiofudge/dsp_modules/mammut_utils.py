"""DSP module for Mammut Utils."""

import numpy as np

from .utils import normalize_audio


def optimize_windowsize(n):
    # Helper since mammut uses it
    from scipy.fft import next_fast_len

    return next_fast_len(n)


def interpolate_angles(angle1, angle2, frac):
    """
    Helper function for phase-aware linear interpolation that accounts for
    phase wrap-around at 2*pi.
    """
    diff = (angle2 - angle1 + np.pi) % (2.0 * np.pi) - np.pi
    return angle1 + frac * diff


def zigzag(input_arr):
    """
    Zigzag frequency mapping algorithm from HyperMammut.
    Converts 1D spectrum to 2D image-like spectrum or vice-versa.
    """
    mode_1dto2d = len(input_arr.shape) == 1

    if mode_1dto2d:
        freqs_input = np.fft.rfft(input_arr)
        n = int(np.sqrt(input_arr.shape[0]) + 0.5)
        nx = n // 2
        ny = n
        freqs_output = np.zeros((nx, ny), dtype=complex)
    else:
        freqs_input = np.fft.rfft2(input_arr)
        nx = freqs_input.shape[0]
        ny = freqs_input.shape[1]
        freqs_output = np.zeros(nx * ny, dtype=complex)

    def one_1d_to_2d(k_idx, x, y):
        if k_idx < len(freqs_input):
            freqs_output[x, y] = freqs_input[k_idx]

    def one_2d_to_1d(k_idx, x, y):
        if k_idx < len(freqs_output):
            freqs_output[k_idx] = freqs_input[x, y]

    if mode_1dto2d:
        one = one_1d_to_2d
    else:
        one = one_2d_to_1d

    inverse = True
    k = 0

    # 1. Top-left triangle
    for i in range(min(nx, ny) + 1):
        for j in range(i):
            if inverse:
                one(k, j, i - j - 1)
            else:
                one(k, i - j - 1, j)
            k += 1
        inverse = not inverse

    # 2. Rectangular middle section (nx > ny)
    if nx > ny:
        for i in range(nx - ny):
            for j in range(ny):
                if inverse:
                    one(k, i + j + 1, ny - j - 1)
                else:
                    one(k, ny + i - j, j)
                k += 1
            inverse = not inverse

    # 3. Rectangular middle section (ny > nx)
    if ny > nx:
        for i in range(ny - nx):
            for j in range(nx, 0, -1):
                if inverse:
                    one(k, nx - j, i + j)
                else:
                    one(k, j - 1, nx + i - j + 1)
                k += 1
            inverse = not inverse

    # 4. Bottom-right triangle
    for i in range(min(nx, ny) - 1, 0, -1):
        for j in range(i):
            if inverse:
                one(k, nx + j - i, ny - j - 1)
            else:
                one(k, nx - j - 1, ny + j - i)
            k += 1
            # Replicating original code's indentation (inside the j loop)
            inverse = not inverse

    if mode_1dto2d:
        # transpose might be unnecessary, but we follow original hypermammut code
        output = np.fft.irfft2(freqs_output.transpose())
    else:
        output = np.fft.irfft(freqs_output)

    output = normalize_audio(output)

    return output
