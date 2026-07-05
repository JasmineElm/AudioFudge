"""DSP module for Moorer Reverb."""

import numpy as np
import scipy.signal as signal

from .io import read_audio, write_audio
from .utils import normalize_audio


def moorer_reverb(
    in_path,
    out_path,
    room_size=0.8,
    damping=0.3,
    wet_dry=0.5,
    width=1.0,
    normalize=False,
):
    """
    James A. Moorer's classic 1979 resonant algorithmic plate/room reverb.
    Features a 6-tap tapped delay line for early reflections, followed by
    6 parallel damped comb filters and a series output all-pass filter.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    rs = float(room_size)
    damp = float(damping)
    wet = float(wet_dry)
    dry = 1.0 - wet
    w_val = float(width)

    stereospread = 23
    delays_r = [2205, 2469, 2690, 2998, 3175, 3439]
    if sr != 44100:
        scale_factor = sr / 44100.0
        delays_r = [int(round(d * scale_factor)) for d in delays_r]

    delays_l = [d + stereospread for d in delays_r]

    delays_early = [877, 1561, 1715, 1825, 3082, 3510]
    if sr != 44100:
        scale_factor = sr / 44100.0
        delays_early = [int(round(d * scale_factor)) for d in delays_early]
    gains_early = [1.02, 0.818, 0.635, 0.719, 0.267, 0.242]

    g1_base = [0.41, 0.43, 0.45, 0.47, 0.48, 0.50]
    g1_list = [min(0.99, g * damp * 2.0) for g in g1_base]

    rev_to_er_delay = int(round(1800 * (sr / 44100.0)))
    allpass_delay = int(round(286 * (sr / 44100.0)))
    allpass_g = 0.7

    out_data = np.zeros((nsamples, nchans), dtype=np.float64)

    def allpass_filt(x, delay_len, gain):
        N = len(x)
        y = np.zeros(N)
        K = delay_len - 1

        x_pad = np.concatenate((np.zeros(K), x))
        y_pad = np.zeros(N + K)

        for start in range(0, N, K):
            end = min(start + K, N)

            x_n = x_pad[start + K : end + K]
            x_n_K = x_pad[start:end]
            y_n_K = y_pad[start:end]

            y_block = gain * x_n + x_n_K - gain * y_n_K
            y_pad[start + K : end + K] = y_block
            y[start:end] = y_block

        return y

    def comb_lp_filt(x, delay_len, feedback, damp_coeff):
        N = len(x)
        y = np.zeros(N)
        g2 = feedback * (1.0 - damp_coeff)
        K = delay_len - 1

        zi = np.zeros(1)

        x_pad = np.concatenate((np.zeros(K + 1), x))
        y_pad = np.zeros(N + K)

        b_lp = [1.0]
        a_lp = [1.0, -damp_coeff]

        for start in range(0, N, K):
            end = min(start + K, N)
            end - start

            x_n_K = x_pad[start + 1 : end + 1]
            x_n_K_1 = x_pad[start:end]
            y_n_K = y_pad[start:end]

            known = x_n_K - damp_coeff * x_n_K_1 + g2 * y_n_K

            y_block, zi = signal.lfilter(b_lp, a_lp, known, zi=zi)
            y_pad[start + K : end + K] = y_block
            y[start:end] = y_block

        return y

    for ch in range(nchans):
        ch_in = data[:, ch].astype(np.float64)

        early_ref = np.zeros(nsamples, dtype=np.float64)
        for d_len, g_val in zip(delays_early, gains_early):
            early_ref += np.concatenate((np.zeros(d_len), ch_in))[:nsamples] * g_val

        delays_comb = delays_l if ch % 2 == 0 else delays_r
        combs_sum = np.zeros(nsamples, dtype=np.float64)
        for i in range(6):
            combs_sum += comb_lp_filt(ch_in, delays_comb[i], rs, g1_list[i])

        rev_tail = allpass_filt(combs_sum, allpass_delay, allpass_g)
        rev_delayed = np.concatenate((np.zeros(rev_to_er_delay), rev_tail))[:nsamples]
        out_data[:, ch] = early_ref + rev_delayed

    wet_channels = np.zeros((nsamples, 2), dtype=np.float64)
    if nchans == 1:
        wet_channels[:, 0] = out_data[:, 0]
        wet_channels[:, 1] = out_data[:, 0]
    else:
        left = out_data[:, 0]
        right = out_data[:, 1]
        mid = 0.5 * (left + right)
        side = 0.5 * (left - right)
        side_scaled = side * w_val
        wet_channels[:, 0] = mid + side_scaled
        wet_channels[:, 1] = mid - side_scaled

    final_out = np.zeros(
        (nsamples, 2 if nchans > 1 or nchans == 2 else 1), dtype=np.float64
    )
    for ch in range(final_out.shape[1]):
        dry_ch = data[:, ch] if ch < nchans else data[:, 0]
        final_out[:, ch] = dry_ch * dry + wet_channels[:, ch] * wet

    final_out = final_out.astype(np.float32)
    if normalize:
        final_out = normalize_audio(final_out)

    write_audio(out_path, final_out, sr)
