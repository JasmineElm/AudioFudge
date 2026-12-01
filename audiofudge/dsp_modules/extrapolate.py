"""DSP module for FScape-style Extrapolate (LPC spectral extrapolation)."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def burg_lpc(data: np.ndarray, m: int) -> np.ndarray:
    """Burg algorithm to compute LPC coefficients."""
    len(data)
    wk1 = data[:-1].copy()
    wk2 = data[1:].copy()
    wkm = np.zeros(m - 1)
    coeffs = np.zeros(m)

    for k in range(m):
        num = np.sum(wk1 * wk2)
        denom = np.sum(wk1**2 + wk2**2)

        if denom > 0:
            f = 2.0 * num / denom
        else:
            f = 1.0

        coeffs[k] = f

        for i in range(k):
            coeffs[i] = wkm[i] - f * wkm[k - 1 - i]

        if k + 1 == m:
            break

        wkm[: k + 1] = coeffs[: k + 1]

        wk1_next = wk1[:-1] - f * wk2[:-1]
        wk2_next = wk2[1:] - f * wk1[1:]
        wk1 = wk1_next
        wk2 = wk2_next

    return coeffs


def linear_prediction_extrapolate(
    data: np.ndarray, lo_idx: int, hi_idx: int, coeffs: np.ndarray, n_future: int
) -> np.ndarray:
    """Linearly predict future values using LPC coefficients and AGC."""
    m = len(coeffs)
    reg = np.zeros(m)

    # Initialize reg with the last m values of the source band, in reverse order
    source_band = data[lo_idx:hi_idx]
    if len(source_band) >= m:
        reg[:] = source_band[-1 : -m - 1 : -1]
    else:
        reg[: len(source_band)] = source_band[::-1]

    future = np.zeros(n_future)
    f1 = 1.0
    max_abs = (
        max(1.0, float(np.max(np.abs(source_band))) * 16.0)
        if len(source_band) > 0
        else 1.0
    )

    for j in range(n_future):
        sum_val = float(np.sum(coeffs * reg))

        # AGC using the original data in the target region as a guide
        orig_val = float(data[hi_idx + j])
        f1 = min(16.0, f1 * 0.99 + 0.01 * abs(orig_val) / max(1e-6, abs(sum_val)))

        predicted = f1 * sum_val
        if not np.isfinite(predicted):
            predicted = 0.0
        else:
            predicted = max(-max_abs, min(max_abs, predicted))
        future[j] = predicted

        # Shift reg
        reg[1:] = reg[:-1]
        reg[0] = predicted

    return future


def extrapolate(
    in_path: str,
    out_path: str,
    lo_freq: float = 0.0,
    hi_freq: float = 440.0,
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Extrapolate high frequencies from lower frequencies using LPC.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - lo_freq: Lower bound of the source band in Hz
    - hi_freq: Upper bound of the source band in Hz
    - window_size: STFT window size
    - hop_size: STFT hop size
    """
    data, sr = read_audio(in_path)
    if len(data) == 0:
        write_audio(out_path, np.zeros((0, 1)), sr)
        return

    channels = 1 if len(data.shape) == 1 else data.shape[1]
    if len(data.shape) == 1:
        data = data.reshape(-1, 1)

    window_size = int(window_size)
    hop_size = int(hop_size)

    window_size = min(window_size, len(data))

    noverlap = window_size - hop_size
    if noverlap >= window_size:
        noverlap = window_size - 1
    elif noverlap < 0:
        noverlap = 0

    freqs = np.fft.rfftfreq(window_size, 1 / sr)
    freq_spacing = freqs[1] - freqs[0] if len(freqs) > 1 else 1.0

    # Sort lo/hi
    lo_f, hi_f = min(lo_freq, hi_freq), max(lo_freq, hi_freq)

    lo_idx = round(lo_f / freq_spacing)
    hi_idx = round(hi_f / freq_spacing)

    lo_idx = max(0, min(lo_idx, len(freqs) - 1))
    hi_idx = max(lo_idx + 1, min(hi_idx, len(freqs) - 1))

    m_coeffs = min(64, hi_idx - lo_idx)

    processed = np.zeros_like(data)

    for ch in range(channels):
        _, _, Zxx = signal.stft(
            data[:, ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )

        # Real and imaginary components
        Zxx_real = Zxx.real.copy()
        Zxx_imag = Zxx.imag.copy()

        n_future = len(freqs) - hi_idx

        if m_coeffs > 0 and n_future > 0:
            for t in range(Zxx.shape[1]):
                real_col = Zxx_real[:, t]
                imag_col = Zxx_imag[:, t]

                # Burg LPC on real part
                coeffs_r = burg_lpc(real_col[lo_idx:hi_idx], m_coeffs)
                pred_r = linear_prediction_extrapolate(
                    real_col, lo_idx, hi_idx, coeffs_r, n_future
                )
                real_col[hi_idx:] = pred_r

                # Burg LPC on imaginary part
                coeffs_i = burg_lpc(imag_col[lo_idx:hi_idx], m_coeffs)
                pred_i = linear_prediction_extrapolate(
                    imag_col, lo_idx, hi_idx, coeffs_i, n_future
                )
                imag_col[hi_idx:] = pred_i

                Zxx_real[:, t] = real_col
                Zxx_imag[:, t] = imag_col

        Zxx_out = Zxx_real + 1j * Zxx_imag

        _, output = signal.istft(Zxx_out, fs=sr, nperseg=window_size, noverlap=noverlap)

        out_len = min(len(output), len(data))
        processed[:out_len, ch] = output[:out_len]

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    write_audio(out_path, processed, sr)
