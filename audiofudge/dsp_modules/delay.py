"""DSP module for Delay."""

import numpy as np

from .chebyshev import hermite_interpolate
from .io import read_audio, write_audio


def _get_lfo_val(phase, shape):
    if shape == "sine":
        return np.sin(2.0 * np.pi * phase)
    elif shape == "square":
        return 1.0 if phase < 0.5 else -1.0
    elif shape == "triangle":
        return (phase * 4.0) - 1.0 if phase < 0.5 else 3.0 - (phase * 4.0)
    elif shape == "rampup":
        return (phase * 2.0) - 1.0
    elif shape == "rampdown":
        return 1.0 - (phase * 2.0)
    return 0.0


def _calculate_filter_coeffs(filter_freq, resonance_pct, sr):
    resonance = resonance_pct / 100.0
    filter_reson = (1.0 - resonance) * (np.sqrt(2.0) - 0.1) + 0.1
    freq = min(filter_freq, sr * 0.5) / sr

    C = 1.0 / (freq * np.pi) if freq < 0.1 else np.tan((0.5 - freq) * np.pi)
    A1 = 1.0 / (1.0 + filter_reson * C + C * C)

    return (
        A1,
        2.0 * A1,
        A1,
        2.0 * (1.0 - C * C) * A1,
        (1.0 - filter_reson * C + C * C) * A1,
    )


def _read_delay(delay_val, write_pos, mask, delay_buffer):
    delay_long = int(np.floor(delay_val))
    frac_l = 1.0 - (delay_val - delay_long)
    r_pos = (write_pos - delay_long) & mask

    idx_y0, idx_y1 = (r_pos - 1) & mask, r_pos & mask
    idx_y2, idx_y3 = (r_pos + 1) & mask, (r_pos + 2) & mask

    return hermite_interpolate(
        frac_l,
        delay_buffer[idx_y0],
        delay_buffer[idx_y1],
        delay_buffer[idx_y2],
        delay_buffer[idx_y3],
    )


def _process_lfo(lfo_phase, lfo_out, lfo_rand_inc, lfo_inc, mod_shape, mod_depth_frac):
    if mod_shape == "random":
        lfo_out += lfo_rand_inc
    else:
        lfo_out = _get_lfo_val(lfo_phase, mod_shape) * mod_depth_frac

    lfo_phase += lfo_inc
    if lfo_phase >= 1.0:
        lfo_phase -= 1.0
        if mod_shape == "random":
            lfo_rand_inc = (
                (np.random.uniform(-1.0, 1.0) * mod_depth_frac) - lfo_out
            ) * lfo_inc

    return lfo_phase, lfo_out, lfo_rand_inc


def _apply_filter_and_dc(
    pre_filter,
    filter_freq,
    feedback,
    A1,
    A2,
    A3,
    B1,
    B2,
    X1,
    X2,
    Y1,
    Y2,
    dc_in1,
    dc_out1,
    dc_R,
):
    if filter_freq > 19000.0:
        pre_clip = pre_filter
    else:
        pre_clip = A1 * pre_filter + A2 * X1 + A3 * X2 - B1 * Y1 - B2 * Y2
        X2[:], X1[:] = X1, pre_filter
        Y2[:], Y1[:] = Y1, pre_clip

    if np.any(np.abs(feedback) > 1.0):
        dc_out0 = pre_clip - dc_in1 + dc_R * dc_out1
        dc_out1[:], dc_in1[:] = dc_out0, pre_clip
        pre_clip = dc_out0

    return pre_clip


def delay_line(
    in_path,
    out_path,
    time_ms=100.0,
    feedback_pct=50.0,
    feedback_invert=False,
    mod_speed=0.2,
    mod_depth=0.0,
    mod_shape="sine",
    env_mod=0.0,
    filter_freq=20000.0,
    resonance_pct=50.0,
    heads=1,
    freeze=False,
):
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    mask = 1048576 - 1
    delay_buffer = np.zeros((1048576, num_chans), dtype=np.float32)
    write_pos = 0

    time_sec = time_ms / 1000.0
    feedback = (feedback_pct / 100.0) * 2.0 * (-1.0 if feedback_invert else 1.0)
    mod_depth_frac = mod_depth / 100.0

    A1, A2, A3, B1, B2 = _calculate_filter_coeffs(filter_freq, resonance_pct, sr)
    X1, X2, Y1, Y2 = (
        np.zeros(num_chans, dtype=np.float32),
        np.zeros(num_chans, dtype=np.float32),
        np.zeros(num_chans, dtype=np.float32),
        np.zeros(num_chans, dtype=np.float32),
    )
    dc_in1, dc_out1, dc_R = (
        np.zeros(num_chans, dtype=np.float32),
        np.zeros(num_chans, dtype=np.float32),
        1.0 - (126.0 / sr),
    )

    lfo_phase, lfo_rand_inc, lfo_out, lfo_inc = 0.75, 0.0, 0.0, mod_speed / sr
    env_array, env_pos, env_total = np.zeros(16384, dtype=np.float32), 0, 0.0

    out_data = np.zeros((nsamples, num_chans), dtype=np.float32)
    delay_time_base = time_sec * sr

    for i in range(nsamples):
        in_sample = data[i]

        in_abs = np.mean(np.abs(in_sample))
        env_total = env_total - env_array[env_pos] + in_abs
        env_array[env_pos] = in_abs
        env_pos = (env_pos + 1) % 16384
        env_mod_val = min((env_total / 16384) * env_mod * 6.0, 1.0)

        lfo_phase, lfo_out, lfo_rand_inc = _process_lfo(
            lfo_phase, lfo_out, lfo_rand_inc, lfo_inc, mod_shape, mod_depth_frac
        )
        delay_samples = (
            delay_time_base
            + (delay_time_base * lfo_out)
            + 2.0
            - ((delay_time_base + (delay_time_base * lfo_out)) * env_mod_val)
        )

        if freeze:
            output = delay_buffer[(write_pos - int(np.floor(delay_samples))) & mask]
            delay_buffer[write_pos] = output
            out_data[i] = output
        else:
            output = _read_delay(delay_samples, write_pos, mask, delay_buffer)

            if heads == 2:
                lfo_phase_2 = (lfo_phase + 0.5) % 1.0
                lfo_out2 = (
                    -lfo_out
                    if mod_shape == "random"
                    else _get_lfo_val(lfo_phase_2, mod_shape) * mod_depth_frac
                )
                delay_samples_2 = (
                    delay_time_base
                    + (delay_time_base * lfo_out2)
                    + 2.0
                    - ((delay_time_base + (delay_time_base * lfo_out2)) * env_mod_val)
                )
                output2 = _read_delay(delay_samples_2, write_pos, mask, delay_buffer)

                tri_val, tri_val2 = (
                    _get_lfo_val(lfo_phase, "triangle"),
                    _get_lfo_val(lfo_phase_2, "triangle"),
                )
                output = (output * (tri_val + 1.0) + output2 * (tri_val2 + 1.0)) * 0.5

            pre_clip = _apply_filter_and_dc(
                (output * feedback) + in_sample,
                filter_freq,
                feedback,
                A1,
                A2,
                A3,
                B1,
                B2,
                X1,
                X2,
                Y1,
                Y2,
                dc_in1,
                dc_out1,
                dc_R,
            )
            delay_buffer[write_pos] = np.arctan(pre_clip) + 1e-6
            out_data[i] = output

        write_pos = (write_pos + 1) & mask

    write_audio(out_path, np.clip(out_data, -1.0, 1.0), sr)
