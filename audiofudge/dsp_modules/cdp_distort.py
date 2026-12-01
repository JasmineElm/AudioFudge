"""DSP module for Cdp Distort."""

import numpy as np

from .io import read_audio, write_audio


def distort(in_path, out_path, mode="repeat", factor=2):
    """
    CDP style waveset distortion.
    Detects zero crossing cycles and repeats, omits, reverses, or fractures them.
    """
    data, sr = read_audio(in_path)
    _nsamples, num_chans = data.shape

    out_chans = []
    for ch in range(num_chans):
        x = data[:, ch]

        # Identify zero crossings by sign changes
        signs = np.sign(x)
        # Carry over zero signs to prevent false zero crossings on zero runs
        for i in range(1, len(signs)):
            if signs[i] == 0:
                signs[i] = signs[i - 1]

        zero_crossings = np.where(np.diff(signs) != 0)[0]

        # A waveset is defined between 3 zero crossings (start, middle, end)
        wavesets = []
        if len(zero_crossings) >= 2:
            start_idx = zero_crossings[0]
            if start_idx > 0:
                wavesets.append(x[:start_idx])

            for idx in range(0, len(zero_crossings) - 2, 2):
                w_start = zero_crossings[idx]
                w_end = zero_crossings[idx + 2]
                wavesets.append(x[w_start:w_end])

            last_end = (
                zero_crossings[-1]
                if len(zero_crossings) % 2 == 1
                else zero_crossings[-2]
            )
            if last_end < len(x):
                wavesets.append(x[last_end:])
        else:
            wavesets.append(x)

        out_wavesets = []
        for w_idx, w in enumerate(wavesets):
            if len(w) == 0:
                continue

            if mode == "repeat":
                for _ in range(factor):
                    out_wavesets.append(w)
            elif mode == "omit":
                if w_idx % factor == 0:
                    out_wavesets.append(w)
                else:
                    out_wavesets.append(np.zeros_like(w))
            elif mode == "reverse":
                if w_idx % factor == 0:
                    out_wavesets.append(w[::-1])
                else:
                    out_wavesets.append(w)
            elif mode == "fracture":
                if factor > 1:
                    orig_indices = np.arange(len(w))
                    new_indices = np.linspace(0, len(w) - 1, len(w) * factor)
                    w_resampled = np.interp(new_indices, orig_indices, w)
                    out_wavesets.append(w_resampled)
                else:
                    out_wavesets.append(w)
            else:
                out_wavesets.append(w)

        out_chans.append(np.concatenate(out_wavesets))

    max_len = max(len(chan_data) for chan_data in out_chans)
    out_padded = []
    for chan_data in out_chans:
        if len(chan_data) < max_len:
            chan_data = np.pad(
                chan_data, (0, max_len - len(chan_data)), mode="constant"
            )
        out_padded.append(chan_data[:max_len])

    out = np.column_stack(out_padded)
    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)


# -----------------------------------------------------------------------------
# 2. Spectral Blurring
# -----------------------------------------------------------------------------
