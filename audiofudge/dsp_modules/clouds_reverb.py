"""DSP module for Clouds Reverb."""

import numpy as np
import scipy.signal

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def clouds_reverb(
    in_path,
    out_path,
    room_size=0.5,
    damping=0.5,
    diffusion=0.625,
    lfo_rate=1.0,
    wet_dry=0.5,
):
    """
    Port of the Mutable Instruments Clouds Dattorro Reverb.
    A figure-of-eight feedback tank with LFO-modulated delay lines,
    lowpass damping, and input diffuser stages.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    # Sum stereo to mono for input to diffuser
    mono_in = np.mean(data, axis=1)

    # Parse parameter envelopes
    room_size_env = parse_envelope(room_size, nsamples, default_val=0.5)
    damping_env = parse_envelope(damping, nsamples, default_val=0.5)
    diffusion_env = parse_envelope(diffusion, nsamples, default_val=0.625)

    # LFOs
    lfo1_inc = (2.0 * np.pi * 0.5 * lfo_rate) / sr
    lfo2_inc = (2.0 * np.pi * 0.3 * lfo_rate) / sr

    lfo1_phase = np.arange(nsamples) * lfo1_inc
    lfo2_phase = np.arange(nsamples) * lfo2_inc

    lfo1_val = np.sin(lfo1_phase)
    lfo2_val = np.sin(lfo2_phase)

    dap1a_delay_arr = 1500.0 + 16.0 * lfo1_val
    dap2a_delay_arr = 1750.0 + 16.0 * lfo2_val

    # Pre-allocate history buffers
    # 5000 is enough padding to cover the maximum delay tap (4781)
    BUF_SIZE = nsamples + 5000
    ap1_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    ap2_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    ap3_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    ap4_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    dap1a_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    dap1b_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    del1_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    dap2a_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    dap2b_hist = np.zeros(BUF_SIZE, dtype=np.float32)
    del2_hist = np.zeros(BUF_SIZE, dtype=np.float32)

    out_left = np.zeros(nsamples, dtype=np.float32)
    out_right = np.zeros(nsamples, dtype=np.float32)

    lp1_state = 0.0
    lp2_state = 0.0

    c_size = 100

    def read_interp(hist, ptr, chunk, delay_arr):
        idx_lower = np.floor(delay_arr).astype(np.int32)
        idx_upper = idx_lower + 1
        frac = delay_arr - idx_lower

        base_indices = ptr - 1 + np.arange(chunk)
        read_idx_lower = base_indices - idx_lower
        read_idx_upper = base_indices - idx_upper

        return (1.0 - frac) * hist[read_idx_lower] + frac * hist[read_idx_upper]

    for i in range(0, nsamples, c_size):
        chunk = min(c_size, nsamples - i)
        ptr = 5000 + i

        x = mono_in[i : i + chunk]
        rs = room_size_env[i : i + chunk]
        damp = damping_env[i : i + chunk]
        diff = diffusion_env[i : i + chunk]

        # 1. Input Diffuser Cascade
        ap1_out_tap = ap1_hist[ptr - 113 : ptr - 113 + chunk]
        ap1_in = x - diff * ap1_out_tap
        ap1_out = ap1_out_tap + diff * ap1_in
        ap1_hist[ptr : ptr + chunk] = ap1_in

        ap2_out_tap = ap2_hist[ptr - 162 : ptr - 162 + chunk]
        ap2_in = ap1_out - diff * ap2_out_tap
        ap2_out = ap2_out_tap + diff * ap2_in
        ap2_hist[ptr : ptr + chunk] = ap2_in

        ap3_out_tap = ap3_hist[ptr - 241 : ptr - 241 + chunk]
        ap3_in = ap2_out - diff * ap3_out_tap
        ap3_out = ap3_out_tap + diff * ap3_in
        ap3_hist[ptr : ptr + chunk] = ap3_in

        ap4_out_tap = ap4_hist[ptr - 399 : ptr - 399 + chunk]
        ap4_in = ap3_out - diff * ap4_out_tap
        ap4_out = ap4_out_tap + diff * ap4_in
        ap4_hist[ptr : ptr + chunk] = ap4_in

        # 2. Reverb Tank Loop
        tank_feed_left = del2_hist[ptr - 4782 : ptr - 4782 + chunk]
        tank_feed_right = del1_hist[ptr - 3411 : ptr - 3411 + chunk]

        # Left Tank Branch
        left_input = ap4_out + rs * tank_feed_right

        dap1a_delay_chunk = dap1a_delay_arr[i : i + chunk]
        dap1a_out_tap = read_interp(dap1a_hist, ptr, chunk, dap1a_delay_chunk)
        dap1a_in = left_input - diff * dap1a_out_tap
        dap1a_out = dap1a_out_tap + diff * dap1a_in
        dap1a_hist[ptr : ptr + chunk] = dap1a_in

        damp_val = damp[0]
        if np.all(damp == damp_val):
            b = [1.0 - damp_val]
            a = [1.0, -damp_val]
            lp1_out, zf = scipy.signal.lfilter(b, a, dap1a_out, zi=[lp1_state])
            lp1_state = zf[0]
        else:
            lp1_out = np.zeros(chunk, dtype=np.float32)
            for k in range(chunk):
                lp1_state = (1.0 - damp[k]) * dap1a_out[k] + damp[k] * lp1_state
                lp1_out[k] = lp1_state

        dap1b_out_tap = dap1b_hist[ptr - 2038 : ptr - 2038 + chunk]
        dap1b_in = lp1_out - diff * dap1b_out_tap
        dap1b_out = dap1b_out_tap + diff * dap1b_in
        dap1b_hist[ptr : ptr + chunk] = dap1b_in

        del1_hist[ptr : ptr + chunk] = dap1b_out

        # Right Tank Branch
        right_input = ap4_out + rs * tank_feed_left

        dap2a_delay_chunk = dap2a_delay_arr[i : i + chunk]
        dap2a_out_tap = read_interp(dap2a_hist, ptr, chunk, dap2a_delay_chunk)
        dap2a_in = right_input - diff * dap2a_out_tap
        dap2a_out = dap2a_out_tap + diff * dap2a_in
        dap2a_hist[ptr : ptr + chunk] = dap2a_in

        damp_val2 = damp[0]
        if np.all(damp == damp_val2):
            b2 = [1.0 - damp_val2]
            a2 = [1.0, -damp_val2]
            lp2_out, zf2 = scipy.signal.lfilter(b2, a2, dap2a_out, zi=[lp2_state])
            lp2_state = zf2[0]
        else:
            lp2_out = np.zeros(chunk, dtype=np.float32)
            for k in range(chunk):
                lp2_state = (1.0 - damp[k]) * dap2a_out[k] + damp[k] * lp2_state
                lp2_out[k] = lp2_state

        dap2b_out_tap = dap2b_hist[ptr - 1663 : ptr - 1663 + chunk]
        dap2b_in = lp2_out - diff * dap2b_out_tap
        dap2b_out = dap2b_out_tap + diff * dap2b_in
        dap2b_hist[ptr : ptr + chunk] = dap2b_in

        del2_hist[ptr : ptr + chunk] = dap2b_out

        # 3. Output taps configuration
        wet_L = (
            0.6 * del2_hist[ptr - 395 : ptr - 395 + chunk]
            + 0.6 * del2_hist[ptr - 4413 : ptr - 4413 + chunk]
            - 0.6 * dap2b_hist[ptr - 235 : ptr - 235 + chunk]
            - 0.6 * del1_hist[ptr - 3121 : ptr - 3121 + chunk]
        )

        wet_R = (
            0.6 * del1_hist[ptr - 290 : ptr - 290 + chunk]
            + 0.6 * del1_hist[ptr - 3101 : ptr - 3101 + chunk]
            - 0.6 * dap1b_hist[ptr - 190 : ptr - 190 + chunk]
            - 0.6 * del2_hist[ptr - 3501 : ptr - 3501 + chunk]
        )

        # 4. Dry/Wet Mix
        dry_L = data[i : i + chunk, 0]
        dry_R = data[i : i + chunk, 1] if nchans > 1 else data[i : i + chunk, 0]

        out_left[i : i + chunk] = (1.0 - wet_dry) * dry_L + wet_dry * wet_L
        out_right[i : i + chunk] = (1.0 - wet_dry) * dry_R + wet_dry * wet_R

    # Clip to legal range
    out_left = np.clip(out_left, -1.0, 1.0)
    out_right = np.clip(out_right, -1.0, 1.0)

    out_data = np.stack([out_left, out_right], axis=1)
    write_audio(out_path, out_data, sr)
