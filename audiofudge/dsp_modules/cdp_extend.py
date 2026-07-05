"""DSP module for CDP Extend."""

import numpy as np

from .io import read_audio, write_audio


def cdp_extend(
    in_path: str,
    out_path: str,
    mode: str = "iterate",
    factor: float = 2.0,
    grain_size_ms: float = 50.0,
) -> None:
    """
    Extends the duration of a sound by iterating or zigzagging grains.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The extension mode ('iterate' or 'zigzag').
        factor: The time extension factor (e.g., 2.0 = double length).
        grain_size_ms: The size of the grains used for extension in milliseconds.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    grain_samples = int(max(1, (grain_size_ms / 1000.0) * sr))

    # Calculate how many times each grain should be repeated on average
    # to achieve the target stretch factor.
    repeats_per_grain = int(round(factor))
    if repeats_per_grain < 1:
        repeats_per_grain = 1

    out_chans = []

    for ch in range(num_chans):
        x = data[:, ch]

        # Split into grains
        num_grains = nsamples // grain_samples
        if num_grains == 0:
            out_chans.append(x)
            continue

        out_signal = []

        for i in range(num_grains):
            start = i * grain_samples
            end = start + grain_samples
            grain = x[start:end]

            if mode == "iterate":
                for _ in range(repeats_per_grain):
                    out_signal.append(grain)
            elif mode == "zigzag":
                for j in range(repeats_per_grain):
                    if j % 2 == 0:
                        out_signal.append(grain)
                    else:
                        out_signal.append(grain[::-1])
            else:
                out_signal.append(grain)

        # Handle remainder
        remainder = nsamples % grain_samples
        if remainder > 0:
            last_grain = x[-remainder:]
            if mode == "iterate":
                for _ in range(repeats_per_grain):
                    out_signal.append(last_grain)
            elif mode == "zigzag":
                for j in range(repeats_per_grain):
                    if j % 2 == 0:
                        out_signal.append(last_grain)
                    else:
                        out_signal.append(last_grain[::-1])
            else:
                out_signal.append(last_grain)

        out_chans.append(np.concatenate(out_signal))

    max_len = max(len(ch) for ch in out_chans)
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
