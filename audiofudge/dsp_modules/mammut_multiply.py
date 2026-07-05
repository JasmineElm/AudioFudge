"""DSP module for Mammut Multiply."""

import numpy as np
import scipy.fft as fft

from .io import read_audio, write_audio
from .mammut_utils import optimize_windowsize
from .utils import normalize_audio


def mammut_multiply(in_path, multiply_path, out_path, mode="convolve"):
    """
    Cross-synthesis of two audio files using full-file global FFT.
    Supported modes: convolve, correlate, fun, a_b, phase_amp
    """
    data1, sr1 = read_audio(in_path)
    data2, sr2 = read_audio(multiply_path)

    num_samples1, num_channels1 = data1.shape
    num_samples2, num_channels2 = data2.shape

    if num_channels1 != num_channels2:
        raise ValueError("Number of channels does not match between the two files.")

    fft_size1 = optimize_windowsize(num_samples1)
    fft_size2 = optimize_windowsize(num_samples2)
    fft_size = max(fft_size1, fft_size2)

    out_channels = []
    for ch in range(num_channels1):
        # Pad and RFFT
        padded_data1 = np.zeros(fft_size, dtype=np.float32)
        padded_data1[:num_samples1] = data1[:, ch]
        spectrum1 = fft.rfft(padded_data1)

        padded_data2 = np.zeros(fft_size, dtype=np.float32)
        padded_data2[:num_samples2] = data2[:, ch]
        spectrum2 = fft.rfft(padded_data2)

        # Combine
        norm_factor = fft_size / 1024.0

        if mode == "convolve":
            out_spec = (spectrum1 * spectrum2) * norm_factor
        elif mode == "correlate":
            out_spec = (spectrum1 * np.conj(spectrum2)) * norm_factor
        elif mode == "fun":
            r1, i1 = spectrum1.real, spectrum1.imag
            r2, i2 = spectrum2.real, spectrum2.imag
            real = (r1 * r2 - i1 * r1) * norm_factor
            imag = (i1 * r2 + r1 * i2) * norm_factor
            out_spec = real + imag * 1j
        elif mode == "a_b":
            amp2 = np.abs(spectrum2) + 1.0
            base_real = np.abs(spectrum1.real)
            base_imag = np.abs(spectrum1.imag)
            with np.errstate(over="ignore"):
                real = np.sign(spectrum1.real) * np.power(
                    base_real, np.clip(amp2, 0.0, 30.0)
                )
                imag = np.sign(spectrum1.imag) * np.power(
                    base_imag, np.clip(amp2, 0.0, 30.0)
                )
            real = np.nan_to_num(real, nan=0.0, posinf=1e10, neginf=-1e10)
            imag = np.nan_to_num(imag, nan=0.0, posinf=1e10, neginf=-1e10)
            out_spec = real + imag * 1j
        elif mode == "phase_amp":
            amp1 = np.abs(spectrum1)
            phi2 = np.angle(spectrum2)
            out_spec = amp1 * np.exp(phi2 * 1j)
        else:
            raise ValueError(f"Unknown multiplication mode: {mode}")

        reconstructed = fft.irfft(out_spec)
        out_channels.append(reconstructed)

    out_samples = np.column_stack(out_channels)
    out_samples = normalize_audio(out_samples)

    write_audio(out_path, out_samples, sr1)


# -----------------------------------------------------------------------------
# 16. HyperMammut (Whole-File FFT Spectral Transformation)
# -----------------------------------------------------------------------------
