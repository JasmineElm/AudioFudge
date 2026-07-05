"""DSP module for Sox Phaser."""

import numpy as np
import scipy.signal

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def sox_phaser(in_path, out_path, speed=0.5, f_min=100.0, f_max=2000.0, feedback=50.0):
    """
    sox: phaser
    LFO-driven multi-stage phase sweep.
    """

    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    speed_env = parse_envelope(speed, nsamples, default_val=0.5)
    phase = 2.0 * np.pi * np.cumsum(speed_env) / sr
    lfo = 0.5 + 0.5 * np.sin(phase)
    freqs = f_min * (f_max / f_min) ** lfo

    stages = 4
    block_size = 128
    out_data = np.zeros_like(data)
    z_states = np.zeros((stages, nchans, 1))

    for start in range(0, nsamples, block_size):
        end = min(nsamples, start + block_size)
        f_val = freqs[start]

        theta = 2.0 * np.pi * f_val / sr
        a_coef = (np.sin(theta / 2.0) - np.cos(theta / 2.0)) / (
            np.sin(theta / 2.0) + np.cos(theta / 2.0)
        )
        b = [a_coef, 1.0]
        a = [1.0, a_coef]

        for ch in range(nchans):
            stage_io = data[start:end, ch]
            for s in range(stages):
                stage_io, z_states[s, ch, :] = scipy.signal.lfilter(
                    b, a, stage_io, zi=z_states[s, ch, :]
                )
            out_data[start:end, ch] = data[start:end, ch] * 0.5 + stage_io * 0.5

    write_audio(out_path, out_data, sr)
