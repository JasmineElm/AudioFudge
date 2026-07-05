"""DSP module for Tape Delay."""

import math

import numpy as np
from scipy.signal import butter, lfilter

from .io import read_audio, write_audio
from .utils import normalize_audio


def tape_delay(
    in_path,
    out_path,
    time_ms=300.0,
    feedback_pct=40.0,
    wow_rate=1.0,
    wow_depth=2.0,
    flutter_rate=15.0,
    flutter_depth=0.5,
    damping=0.3,
    wet_dry=0.5,
    normalize=False,
):
    """
    Analog tape delay emulator with wow and flutter speed modulation.
    Wow introduces slow, periodic speed drifts (LFO), while flutter models
    faster, random mechanical motor speeds.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    t_ms = float(time_ms)
    fb = float(feedback_pct) * 0.01
    w_rate = float(wow_rate)
    w_depth = float(wow_depth)
    f_rate = float(flutter_rate)
    f_depth = float(flutter_depth)
    damp = float(damping)
    wet = float(wet_dry)
    dry = 1.0 - wet

    t_axis = np.arange(nsamples) / sr
    wow_lfo = np.sin(2.0 * np.pi * w_rate * t_axis)

    rng = np.random.default_rng(42)
    noise_raw = rng.uniform(-1.0, 1.0, nsamples)
    b_f, a_f = butter(2, min(0.49, f_rate / (sr * 0.5)), btype="low")
    flutter_lfo = lfilter(b_f, a_f, noise_raw)
    flutter_lfo = normalize_audio(flutter_lfo)

    max_delay_ms = t_ms + w_depth + f_depth + 100.0
    max_delay_samples = int(math.ceil(max_delay_ms * 0.001 * sr))

    out_data = np.zeros((nsamples, nchans), dtype=np.float64)

    for ch in range(nchans):
        ch_in = data[:, ch].astype(np.float64)
        ch_out = np.zeros(nsamples, dtype=np.float64)

        buf = np.zeros(max_delay_samples + 10, dtype=np.float64)
        write_idx = 0
        last_fb = 0.0

        for n in range(nsamples):
            in_val = ch_in[n]
            mod_time = t_ms + w_depth * wow_lfo[n] + f_depth * flutter_lfo[n]
            mod_samples = mod_time * 0.001 * sr
            mod_samples = max(1.0, min(max_delay_samples - 2, mod_samples))

            read_ptr = (write_idx - mod_samples) % max_delay_samples
            idx_floor = int(math.floor(read_ptr))
            frac = read_ptr - idx_floor
            val1 = buf[idx_floor % max_delay_samples]
            val2 = buf[(idx_floor + 1) % max_delay_samples]
            read_val = (1.0 - frac) * val1 + frac * val2

            fb_val = (1.0 - damp) * read_val + damp * last_fb
            last_fb = fb_val

            ch_out[n] = read_val
            buf[write_idx] = in_val + fb_val * fb
            write_idx = (write_idx + 1) % max_delay_samples

        out_data[:, ch] = ch_out

    final_out = np.zeros((nsamples, nchans), dtype=np.float64)
    for ch in range(nchans):
        final_out[:, ch] = data[:, ch] * dry + out_data[:, ch] * wet

    final_out = final_out.astype(np.float32)
    if normalize:
        final_out = normalize_audio(final_out)

    write_audio(out_path, final_out, sr)
