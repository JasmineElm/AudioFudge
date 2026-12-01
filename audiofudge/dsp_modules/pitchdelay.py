"""DSP module for Pitchdelay."""

import numpy as np

from .chebyshev import hermite_interpolate
from .io import read_audio, write_audio


def pitch_delay(
    in_path, out_path, time_ms=300.0, shift=0.0, feedback_pct=50.0, loop_depth_pct=25.0
):
    """
    Time-domain pitch shifting using dual crossfading taps.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    buffer_size = 1048576
    mask = buffer_size - 1
    delay_buffer = np.zeros((buffer_size, num_chans), dtype=np.float32)
    write_pos = 0

    time_sec = time_ms / 1000.0
    feedback = (feedback_pct / 100.0) * 2.0  # Tom's code scales by 2.0
    loop_depth = loop_depth_pct / 100.0

    pitch_factor = 2.0 ** (shift / 12.0)
    ramp_increment = pitch_factor - 1.0
    ramp_out_a = 0.0

    dc_in1 = np.zeros(num_chans, dtype=np.float32)
    dc_out1 = np.zeros(num_chans, dtype=np.float32)
    dc_R = 1.0 - (126.0 / sr)

    out_data = np.zeros((nsamples, num_chans), dtype=np.float32)

    def get_triangle_val(phase):
        return (phase * 4.0) - 1.0 if phase < 0.5 else 3.0 - (phase * 4.0)

    for i in range(nsamples):
        in_sample = data[i]

        delay_time = time_sec * sr
        loop_depth = max(loop_depth, 0.01)

        ramp_out_a += ramp_increment
        ramp_out_b = ramp_out_a + (delay_time * loop_depth)

        max_delay_mod = delay_time * loop_depth
        min_delay_mod = -max_delay_mod

        while ramp_out_a > max_delay_mod:
            ramp_out_a -= 2.0 * max_delay_mod
        while ramp_out_b > max_delay_mod:
            ramp_out_b -= 2.0 * max_delay_mod
        while ramp_out_a <= min_delay_mod:
            ramp_out_a += 2.0 * max_delay_mod
        while ramp_out_b <= min_delay_mod:
            ramp_out_b += 2.0 * max_delay_mod

        phase_a = (ramp_out_a + max_delay_mod) / (2.0 * max_delay_mod)
        phase_b = (ramp_out_b + max_delay_mod) / (2.0 * max_delay_mod)

        delay_time_a = delay_time - ramp_out_a + 2.0
        delay_time_b = delay_time - ramp_out_b + 2.0

        def read_delay(delay_val: float, current_write_pos: int) -> float:
            delay_long = int(np.floor(delay_val))
            frac = delay_val - delay_long
            frac_l = 1.0 - frac
            r_pos = (current_write_pos - delay_long) & mask

            idx_y0 = (r_pos - 1) & mask
            idx_y1 = (r_pos + 0) & mask
            idx_y2 = (r_pos + 1) & mask
            idx_y3 = (r_pos + 2) & mask

            return hermite_interpolate(
                frac_l,
                delay_buffer[idx_y0],
                delay_buffer[idx_y1],
                delay_buffer[idx_y2],
                delay_buffer[idx_y3],
            )

        output_a = read_delay(delay_time_a, write_pos)
        output_b = read_delay(delay_time_b, write_pos)

        tri_a = get_triangle_val(phase_a)
        tri_b = get_triangle_val(phase_b)

        output = (output_a * (tri_a + 1.0) + output_b * (tri_b + 1.0)) * 0.5

        pre_clip = (output * feedback) + in_sample

        dc_in0 = pre_clip
        dc_out0 = dc_in0 - dc_in1 + dc_R * dc_out1
        dc_out1 = dc_out0.copy()
        dc_in1 = dc_in0.copy()
        pre_clip = dc_out0

        clip_factor = 1.0
        delay_buffer[write_pos] = np.arctan(pre_clip * clip_factor) / clip_factor + 1e-6
        out_data[i] = output

        write_pos = (write_pos + 1) & mask

    out_data = np.clip(out_data, -1.0, 1.0)
    write_audio(out_path, out_data, sr)


# -----------------------------------------------------------------------------
# 13. Granular Delay / Bubbler
# -----------------------------------------------------------------------------
