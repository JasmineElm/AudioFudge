"""DSP module for Cdp Texture."""

import numpy as np

from .io import read_audio, write_audio


def texture(
    in_path,
    out_path,
    density=20.0,
    grain_dur=0.1,
    dur=5.0,
    pitch_shift=0.0,
    pitch_var=0.0,
    pan_var=0.5,
):
    """
    Generates an offline sound texture by scattering panned, pitched grains from the source file.
    """
    data, sr = read_audio(in_path)
    if data.shape[1] > 1:
        data_mono = np.mean(data, axis=1)
    else:
        data_mono = data[:, 0]

    out_samples = int(dur * sr)
    out_buffer = np.zeros((out_samples, 2), dtype=np.float32)

    num_grains = int(dur * density)
    if num_grains < 1:
        num_grains = 1

    start_times = np.random.uniform(0.0, max(0.1, dur - grain_dur), num_grains)

    for start_time in start_times:
        grain_samples_len = int(grain_dur * sr)
        if grain_samples_len < 16:
            grain_samples_len = 16

        ch_pitch = pitch_shift + np.random.uniform(-1.0, 1.0) * pitch_var
        ratio = 2.0 ** (-ch_pitch / 12.0)

        read_len = int(np.ceil(grain_samples_len * ratio))
        if read_len < 4:
            read_len = 4

        if len(data_mono) > read_len:
            src_start = np.random.randint(0, len(data_mono) - read_len)
        else:
            src_start = 0

        src_samples = data_mono[src_start : src_start + read_len]
        if len(src_samples) < read_len:
            src_samples = np.pad(
                src_samples, (0, read_len - len(src_samples)), mode="constant"
            )

        orig_indices = np.arange(len(src_samples))
        new_indices = np.linspace(0, len(src_samples) - 1, grain_samples_len)
        grain_samples = np.interp(new_indices, orig_indices, src_samples)

        window = np.hanning(grain_samples_len)
        grain_samples *= window

        pan = np.random.uniform(0.5 - pan_var * 0.5, 0.5 + pan_var * 0.5)
        pan = np.clip(pan, 0.0, 1.0)
        gain_l = np.cos(pan * np.pi * 0.5)
        gain_r = np.sin(pan * np.pi * 0.5)

        out_start = int(start_time * sr)
        out_end = out_start + grain_samples_len

        if out_end > out_samples:
            overlap_len = out_samples - out_start
            if overlap_len > 0:
                out_buffer[out_start:out_samples, 0] += (
                    grain_samples[:overlap_len] * gain_l
                )
                out_buffer[out_start:out_samples, 1] += (
                    grain_samples[:overlap_len] * gain_r
                )
        else:
            out_buffer[out_start:out_end, 0] += grain_samples * gain_l
            out_buffer[out_start:out_end, 1] += grain_samples * gain_r

    max_val = np.max(np.abs(out_buffer))
    if max_val > 1.0:
        out_buffer /= max_val

    write_audio(out_path, out_buffer, sr)
