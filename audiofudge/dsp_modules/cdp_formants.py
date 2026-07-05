"""DSP module for Cdp Formants."""

import numpy as np
import scipy.fft as fft

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .morphfilter import make_morphfilter_windows


def get_cepstral_envelope(mags, lifter_coeff):
    """
    Extracts the smooth spectral envelope of magnitudes using liftered cepstrum.
    """
    log_mags = np.log(mags + 1e-8)

    mirrored = np.concatenate([log_mags, log_mags[-2:0:-1]], axis=0)
    cepstrum = fft.ifft(mirrored, axis=0).real

    liftered = np.zeros_like(cepstrum)
    liftered[:lifter_coeff] = cepstrum[:lifter_coeff]
    liftered[-lifter_coeff + 1 :] = cepstrum[-lifter_coeff + 1 :]

    log_env = fft.fft(liftered, axis=0).real
    env = np.exp(log_env[: mags.shape[0]])
    return env


def shift_envelope(env, shift_factor):
    """
    Rescales a spectral envelope along the frequency axis.
    """
    half_fft_p1 = env.shape[0]
    num_chans = env.shape[1]

    shifted = np.zeros_like(env)
    x_orig = np.arange(half_fft_p1)

    # Prevent divide by zero if an envelope passes through exactly 0.0
    if abs(shift_factor) < 1e-6:
        shift_factor = 1e-6 if shift_factor >= 0 else -1e-6

    x_new = x_orig / shift_factor

    for ch in range(num_chans):
        shifted[:, ch] = np.interp(
            x_new, x_orig, env[:, ch], left=env[0, ch], right=env[-1, ch]
        )
    return shifted


def formants(in_path, out_path, shift=1.0, lifter_coeff=30, fft_size=2048):
    """
    Shifts the spectral envelope formants without shifting pitch.
    Supports time-varying formant shift envelopes.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    block_size = fft_size // 4
    analysis_win, synthesis_win = make_morphfilter_windows(fft_size, block_size)

    padded_data = np.pad(data, ((fft_size, fft_size), (0, 0)), mode="constant")
    out_len = len(padded_data)
    out_buffer = np.zeros((out_len, num_chans), dtype=np.float32)

    num_blocks = (out_len - fft_size) // block_size
    shift_env = parse_envelope(shift, num_blocks, default_val=1.0)

    for b in range(num_blocks):
        start_idx = b * block_size
        end_idx = start_idx + fft_size

        block_in = padded_data[start_idx:end_idx] * analysis_win[:, np.newaxis]
        freqs = fft.rfft(block_in, axis=0)

        mags = np.abs(freqs)
        phases = np.angle(freqs)

        env = get_cepstral_envelope(mags, lifter_coeff)
        env_shifted = shift_envelope(env, shift_env[b])

        env_safe = np.where(env > 1e-8, env, 1e-8)
        excitation = mags / env_safe

        new_mags = excitation * env_shifted
        new_freqs = new_mags * np.exp(1j * phases)

        block_out = fft.irfft(new_freqs, n=fft_size, axis=0)
        out_buffer[start_idx:end_idx] += block_out * synthesis_win[:, np.newaxis]

    final_out = out_buffer[fft_size : fft_size + nsamples]
    final_out = np.clip(final_out, -1.0, 1.0)
    write_audio(out_path, final_out, sr)


# -----------------------------------------------------------------------------
# 4. Spectral Combiner
# -----------------------------------------------------------------------------
