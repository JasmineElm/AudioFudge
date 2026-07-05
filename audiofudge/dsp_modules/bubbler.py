"""DSP module for Bubbler."""

import numpy as np

from .chebyshev import hermite_interpolate
from .io import read_audio, write_audio


def bubbler(
    in_path,
    out_path,
    time_ms=500.0,
    density=0.8,
    grain_size=0.2,
    grain_size_var=0.0,
    grain_start_var=0.0,
    time_var=0.0,
    reversal=0.0,
    pitch_shift=0.0,
    pitch_var=0.0,
    feedback_pct=0.0,
    filter_freq=20000.0,
    resonance_pct=50.0,
):
    """
    Granular delay (Bubbler) with 8 randomized grain voices, feedback filter, and soft clipping.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    buffer_size = 1048576
    mask = buffer_size - 1
    delay_buffer = np.zeros((buffer_size, num_chans), dtype=np.float32)
    write_pos = 0

    time_sec = time_ms / 1000.0
    feedback = (feedback_pct / 100.0) * 2.0  # Tom's code scales by 2.0

    # Filter setup
    resonance = resonance_pct / 100.0
    filter_reson = (1.0 - resonance) * (np.sqrt(2.0) - 0.1) + 0.1
    if filter_freq > sr * 0.5:
        filter_freq = sr * 0.5
    f0 = filter_freq / sr
    if f0 < 0.1:
        C = 1.0 / (f0 * np.pi)
    else:
        C = np.tan((0.5 - f0) * np.pi)
    A1 = 1.0 / (1.0 + filter_reson * C + C * C)
    A2 = 2.0 * A1
    A3 = A1
    B1 = 2.0 * (1.0 - C * C) * A1
    B2 = (1.0 - filter_reson * C + C * C) * A1

    X1 = np.zeros(num_chans, dtype=np.float32)
    X2 = np.zeros(num_chans, dtype=np.float32)
    Y1 = np.zeros(num_chans, dtype=np.float32)
    Y2 = np.zeros(num_chans, dtype=np.float32)

    dc_in1 = np.zeros(num_chans, dtype=np.float32)
    dc_out1 = np.zeros(num_chans, dtype=np.float32)
    dc_R = 1.0 - (126.0 / sr)

    class Grain:
        def __init__(self):
            self.active = False
            self.start = 0
            self.length = 0
            self.end = 0
            self.attackend = 0
            self.decaystart = 0
            self.divisor = 0.0
            self.delay = 0.0
            self.read_pos = 0.0
            self.increment = 0.0

    grains = [Grain() for _ in range(8)]
    last_grain_sample = -1000000.0
    out_data = np.zeros((nsamples, num_chans), dtype=np.float32)

    for current_sample in range(nsamples):
        in_sample = data[current_sample]
        delay_time_samples = (time_sec * sr) + 2.0

        if grain_size <= 0.0:
            current_grain_size = 0.001
        else:
            current_grain_size = grain_size

        grain_samples = current_grain_size * 0.5 * delay_time_samples
        if density > 0.0:
            grain_spacing = grain_samples / (8.0 * density)
        else:
            grain_spacing = 1e15

        if last_grain_sample + grain_spacing < current_sample:
            for g in grains:
                if not g.active:
                    last_grain_sample = current_sample
                    g.active = True
                    g.start = int(
                        current_sample
                        + np.random.uniform(0.0, 1.0) * grain_spacing * grain_start_var
                    )

                    size_var_val = np.random.uniform(-1.0, 1.0) * grain_size_var
                    g.length = int(grain_samples + (grain_samples * size_var_val))
                    g.end = g.start + g.length

                    if g.length > 0:
                        if g.length / sr > 0.1:
                            g.attackend = int(g.start + (0.05 * sr))
                            g.decaystart = int(g.end - (0.05 * sr))
                            g.divisor = 1.0 / (0.1 * sr)
                        else:
                            g.divisor = 1.0 / g.length
                            g.attackend = g.decaystart = 0
                    else:
                        g.divisor = 1.0

                    pitch_offset = (
                        pitch_shift + np.random.uniform(-1.0, 1.0) * pitch_var
                    )
                    freq_ratio = 2.0 ** (pitch_offset / 12.0)
                    g.increment = freq_ratio

                    time_var_val = np.random.uniform(-1.0, 1.0) * time_var
                    g.delay = (delay_time_samples * g.increment) + (
                        delay_time_samples * time_var_val
                    )
                    g.read_pos = write_pos - g.delay

                    if np.random.uniform(0.0, 1.0) < reversal:
                        g.increment = -g.increment
                    break

        output = np.zeros(num_chans, dtype=np.float32)
        for g in grains:
            if g.active and current_sample >= g.start:
                r_pos = int(np.floor(g.read_pos))
                delay_frac = g.read_pos - r_pos
                delay_frac_l = 1.0 - delay_frac

                idx_y0 = (r_pos - 1) & mask
                idx_y1 = (r_pos + 0) & mask
                idx_y2 = (r_pos + 1) & mask
                idx_y3 = (r_pos + 2) & mask

                grain_out = hermite_interpolate(
                    delay_frac_l,
                    delay_buffer[idx_y0],
                    delay_buffer[idx_y1],
                    delay_buffer[idx_y2],
                    delay_buffer[idx_y3],
                )

                if g.attackend == g.decaystart:
                    env = 0.5 - 0.5 * np.cos(
                        2.0 * np.pi * (current_sample - g.start) * g.divisor
                    )
                elif current_sample <= g.attackend:
                    env = 0.5 - 0.5 * np.cos(
                        2.0 * np.pi * (current_sample - g.start) * g.divisor
                    )
                elif current_sample >= g.decaystart:
                    env = 0.5 - 0.5 * np.cos(
                        2.0
                        * np.pi
                        * (current_sample - (g.decaystart + 0.05 * sr))
                        * g.divisor
                    )
                else:
                    env = 1.0

                output += grain_out * env * 0.5
                g.read_pos += g.increment

                while g.read_pos >= buffer_size:
                    g.read_pos -= buffer_size
                while g.read_pos < 0.0:
                    g.read_pos += buffer_size

        pre_filter = (output * feedback) + in_sample

        if filter_freq > 19000.0:
            pre_clip = pre_filter
        else:
            pre_clip = A1 * pre_filter + A2 * X1 + A3 * X2 - B1 * Y1 - B2 * Y2
            X2 = X1.copy()
            X1 = pre_filter.copy()
            Y2 = Y1.copy()
            Y1 = pre_clip.copy()

        dc_in0 = pre_clip
        dc_out0 = dc_in0 - dc_in1 + dc_R * dc_out1
        dc_out1 = dc_out0.copy()
        dc_in1 = dc_in0.copy()
        pre_clip = dc_out0

        clip_factor = 1.0
        delay_buffer[write_pos] = np.arctan(pre_clip * clip_factor) / clip_factor + 1e-6
        out_data[current_sample] = output

        write_pos = (write_pos + 1) & mask

        for g in grains:
            if current_sample > g.end:
                g.active = False

    out_data = np.clip(out_data, -1.0, 1.0)
    write_audio(out_path, out_data, sr)
