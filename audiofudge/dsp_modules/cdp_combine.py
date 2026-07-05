"""DSP module for Cdp Combine."""

import numpy as np
import scipy.fft as fft

from .io import read_audio, write_audio
from .morphfilter import make_morphfilter_windows


def combine(in_path, target_path, out_path, mode="max", fft_size=1024):
    """
    Combines spectral bands from two files bin-by-bin.
    """
    data1, sr = read_audio(in_path)
    data2, sr2 = read_audio(target_path)

    nsamples = min(len(data1), len(data2))
    num_chans = min(data1.shape[1], data2.shape[1])

    data1 = data1[:nsamples, :num_chans]
    data2 = data2[:nsamples, :num_chans]

    block_size = fft_size // 4
    analysis_win, synthesis_win = make_morphfilter_windows(fft_size, block_size)

    padded_data1 = np.pad(data1, ((fft_size, fft_size), (0, 0)), mode="constant")
    padded_data2 = np.pad(data2, ((fft_size, fft_size), (0, 0)), mode="constant")

    out_len = len(padded_data1)
    out_buffer = np.zeros((out_len, num_chans), dtype=np.float32)

    num_blocks = (out_len - fft_size) // block_size
    for b in range(num_blocks):
        start_idx = b * block_size
        end_idx = start_idx + fft_size

        b_in1 = padded_data1[start_idx:end_idx] * analysis_win[:, np.newaxis]
        b_in2 = padded_data2[start_idx:end_idx] * analysis_win[:, np.newaxis]

        freqs1 = fft.rfft(b_in1, axis=0)
        freqs2 = fft.rfft(b_in2, axis=0)

        mag1, phase1 = np.abs(freqs1), np.angle(freqs1)
        mag2, phase2 = np.abs(freqs2), np.angle(freqs2)

        if mode == "max":
            out_mag = np.maximum(mag1, mag2)
            out_phase = np.where(mag1 >= mag2, phase1, phase2)
        elif mode == "min":
            out_mag = np.minimum(mag1, mag2)
            out_phase = np.where(mag1 <= mag2, phase1, phase2)
        elif mode == "interleave":
            out_mag = np.zeros_like(mag1)
            out_phase = np.zeros_like(phase1)
            out_mag[0::2] = mag1[0::2]
            out_mag[1::2] = mag2[1::2]
            out_phase[0::2] = phase1[0::2]
            out_phase[1::2] = phase2[1::2]
        elif mode == "multiply":
            out_mag = mag1 * mag2
            out_phase = phase1
        else:
            out_mag = mag1
            out_phase = phase1

        combined_freqs = out_mag * np.exp(1j * out_phase)
        block_out = fft.irfft(combined_freqs, n=fft_size, axis=0)
        out_buffer[start_idx:end_idx] += block_out * synthesis_win[:, np.newaxis]

    final_out = out_buffer[fft_size : fft_size + nsamples]
    final_out = np.clip(final_out, -1.0, 1.0)
    write_audio(out_path, final_out, sr)


# -----------------------------------------------------------------------------
# 5. Offline Texture Generator
# -----------------------------------------------------------------------------
