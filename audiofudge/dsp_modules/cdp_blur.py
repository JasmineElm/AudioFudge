"""DSP module for Cdp Blur."""

import numpy as np
import scipy.fft as fft

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .morphfilter import make_morphfilter_windows


def blur(in_path, out_path, blur_factor=0.95, fft_size=1024, overlap=4):
    """
    Time-averages spectral magnitude bins to create a wash or smearing effect.
    Supports time-varying blur envelopes.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    block_size = fft_size // overlap
    analysis_win, synthesis_win = make_morphfilter_windows(fft_size, block_size)

    padded_data = np.pad(data, ((fft_size, fft_size), (0, 0)), mode="constant")
    out_len = len(padded_data)
    out_buffer = np.zeros((out_len, num_chans), dtype=np.float32)

    num_blocks = (out_len - fft_size) // block_size
    half_fft = fft_size // 2
    running_mag = np.zeros((half_fft + 1, num_chans), dtype=np.float32)

    blur_env = parse_envelope(blur_factor, num_blocks, default_val=0.95)

    for b in range(num_blocks):
        start_idx = b * block_size
        end_idx = start_idx + fft_size

        block_in = padded_data[start_idx:end_idx] * analysis_win[:, np.newaxis]
        freqs = fft.rfft(block_in, axis=0)

        mags = np.abs(freqs)
        phases = np.angle(freqs)

        bf = blur_env[b]
        running_mag = bf * running_mag + (1.0 - bf) * mags
        blurred_freqs = running_mag * np.exp(1j * phases)

        block_out = fft.irfft(blurred_freqs, n=fft_size, axis=0)
        out_buffer[start_idx:end_idx] += block_out * synthesis_win[:, np.newaxis]

    final_out = out_buffer[fft_size : fft_size + nsamples]
    final_out = np.clip(final_out, -1.0, 1.0)
    write_audio(out_path, final_out, sr)


# -----------------------------------------------------------------------------
# 3. Independent Formant Shifter
# -----------------------------------------------------------------------------
