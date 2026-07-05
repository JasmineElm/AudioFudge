"""DSP module for Sox Flanger."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def sox_flanger(
    in_path, out_path, delay_ms=2.0, depth_ms=2.0, speed=0.5, feedback=50.0
):
    """
    sox: flanger
    Modulated feedback delay line.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    speed_env = parse_envelope(speed, nsamples, default_val=0.5)
    delay_base = (delay_ms / 1000.0) * sr
    depth_samples = (depth_ms / 1000.0) * sr

    phase = 2.0 * np.pi * np.cumsum(speed_env) / sr
    mod_delay = delay_base + depth_samples * np.sin(phase)
    mod_delay = np.clip(mod_delay, 0, len(data) - 1)

    fb = feedback / 100.0
    out_data = np.zeros_like(data)

    for ch in range(nchans):
        out_ch = np.zeros(nsamples, dtype=np.float32)
        for i in range(nsamples):
            d = mod_delay[i]
            read_idx = i - d
            if read_idx >= 0:
                idx_floor = int(read_idx)
                frac = read_idx - idx_floor
                delayed_val = (1.0 - frac) * out_ch[idx_floor] + frac * out_ch[
                    min(nsamples - 1, idx_floor + 1)
                ]
            else:
                delayed_val = 0.0

            out_ch[i] = data[i, ch] + fb * delayed_val

        out_data[:, ch] = out_ch

    write_audio(out_path, out_data, sr)
