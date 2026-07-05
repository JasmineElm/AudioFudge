"""DSP module for Ringmod."""

import numpy as np

from . import windows
from .io import read_audio, write_audio
from .utils import normalize_audio


def _process_ringmod_blocks(
    in_data, mod_data, out_samples, win, size_impulse, num_blocks, min_len, num_chans
):
    for block_idx in range(num_blocks):
        start_samp = block_idx * size_impulse
        chunk_len = min(size_impulse, min_len - start_samp)

        for chan in range(num_chans):
            in_chunk = in_data[
                start_samp : start_samp + chunk_len,
                chan if chan < in_data.shape[1] else 0,
            ]
            mod_chunk = mod_data[
                start_samp : start_samp + chunk_len,
                chan if chan < mod_data.shape[1] else 0,
            ]

            res = in_chunk * mod_chunk
            if win is not None:
                win_len = min(len(win), len(res))
                res[:win_len] *= win[:win_len]

            out_samples[start_samp : start_samp + chunk_len, chan] = res


def ringmod(in_path, modulator_path, out_path, window_type="rectangle"):
    in_data, sr = read_audio(in_path)
    mod_data, _ = read_audio(modulator_path)

    min_len = min(len(in_data), len(mod_data))
    num_chans = max(in_data.shape[1], mod_data.shape[1])

    size_impulse = 128
    num_blocks = (min_len + size_impulse - 1) // size_impulse
    out_samples = np.zeros((min_len, num_chans), dtype=np.float32)

    win = (
        windows.get_window(window_type, 2 * size_impulse - 1)
        if window_type.upper() != "RECTANGLE"
        else None
    )

    _process_ringmod_blocks(
        in_data,
        mod_data,
        out_samples,
        win,
        size_impulse,
        num_blocks,
        min_len,
        num_chans,
    )

    out_samples = normalize_audio(out_samples)

    write_audio(out_path, out_samples, sr)
