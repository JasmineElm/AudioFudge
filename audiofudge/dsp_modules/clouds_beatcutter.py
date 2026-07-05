"""DSP module for Clouds Beatcutter."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def clouds_beatcutter(
    in_path,
    out_path,
    loop_len_ms=1000.0,
    slice_count=8,
    speed=1.0,
    reverse=False,
    scratch=0.0,
):
    """
    Mutable Instruments Clouds Looping Delay / Beat Cutter mode.
    Maintains a circular buffer, freezes it, divides it into slices,
    and loops them with playback speed/scratch modulations.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    # Slices are cut from a window of loop_len_ms
    loop_len_samples = int((loop_len_ms / 1000.0) * sr)
    loop_len_samples = min(loop_len_samples, nsamples)

    if loop_len_samples <= 0:
        loop_len_samples = sr

    # Evaluate speed and scratch envelopes
    speed_env = parse_envelope(speed, nsamples, default_val=1.0)
    scratch_env = parse_envelope(scratch, nsamples, default_val=0.0)

    slice_len = loop_len_samples // slice_count

    out_channels = []

    for ch in range(nchans):
        ch_data = data[:, ch]
        out_ch = np.zeros(nsamples, dtype=np.float32)

        loop_buffer = ch_data[:loop_len_samples]
        play_pos = 0.0

        for i in range(nsamples):
            sp = speed_env[i]
            scr = scratch_env[i]

            if scr > 0.0:
                curr_base = scr * (loop_len_samples - 1)
            else:
                play_pos += sp * (-1.0 if reverse else 1.0)
                curr_base = play_pos

            slice_idx = int((i // slice_len) % slice_count)
            slice_start = slice_idx * slice_len

            relative_pos = int(curr_base) % slice_len
            pos = slice_start + relative_pos
            pos = np.clip(pos, 0, loop_len_samples - 1)

            out_ch[i] = loop_buffer[pos]

        out_channels.append(out_ch)

    out_data = np.stack(out_channels, axis=1)
    write_audio(out_path, out_data, sr)
