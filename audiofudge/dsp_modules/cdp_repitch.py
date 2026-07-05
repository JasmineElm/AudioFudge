"""DSP module for CDP Repitch."""

import numpy as np

from .io import read_audio, write_audio
from .utils import normalize_audio


def cdp_repitch(
    in_path: str, out_path: str, mode: str = "quantize", target_hz: float = 261.63
) -> None:
    """
    Repitches the audio by analyzing zero-crossing wavesets and resampling them
    to match a target frequency.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The repitch mode (e.g., 'quantize').
        target_hz: The target fundamental frequency in Hz.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    # Target waveset length (1 cycle of the target frequency)
    target_waveset_samples = sr / target_hz

    out_chans = []
    for ch in range(num_chans):
        x = data[:, ch]

        # Identify zero crossings by sign changes
        signs = np.sign(x)
        for i in range(1, len(signs)):
            if signs[i] == 0:
                signs[i] = signs[i - 1]

        zero_crossings = np.where(np.diff(signs) != 0)[0]

        # Extract wavesets (between every 2 zero crossings to form a full cycle)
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
        for w in wavesets:
            if len(w) < 4:
                out_wavesets.append(w)
                continue

            if mode == "quantize":
                # Resample this waveset so its length matches the target frequency's period
                orig_indices = np.arange(len(w))

                # To maintain the original pitch contour slightly or just force flat:
                # We'll force it flat to the target_hz
                new_len = int(round(target_waveset_samples))
                if new_len < 2:
                    new_len = 2

                new_indices = np.linspace(0, len(w) - 1, new_len)
                w_resampled = np.interp(new_indices, orig_indices, w)
                out_wavesets.append(w_resampled)
            else:
                out_wavesets.append(w)

        if len(out_wavesets) > 0:
            out_chans.append(np.concatenate(out_wavesets))
        else:
            out_chans.append(np.zeros(0))

    max_len = max(len(ch) for ch in out_chans)
    out_padded = []
    for chan_data in out_chans:
        if len(chan_data) < max_len:
            chan_data = np.pad(
                chan_data, (0, max_len - len(chan_data)), mode="constant"
            )
        out_padded.append(chan_data[:max_len])

    out = np.column_stack(out_padded)

    # Normalize because waveset stretching can stack energy
    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
