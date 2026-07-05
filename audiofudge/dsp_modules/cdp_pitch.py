"""DSP module for CDP Pitch."""

import numpy as np

from .io import read_audio, write_audio
from .utils import normalize_audio


def cdp_pitch(
    in_path: str,
    out_path: str,
    mode: str = "transp",
    semitones: float = 2.0,
    grain_size_ms: float = 30.0,
) -> None:
    """
    Transposes the pitch of the audio using a time-domain granular approach.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        mode: The pitch mode (currently only 'transp' is supported).
        semitones: Pitch shift in semitones.
        grain_size_ms: Grain size in milliseconds.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    grain_size = int(max(1, (grain_size_ms / 1000.0) * sr))
    overlap = int(grain_size * 0.5)
    hop_size = grain_size - overlap

    pitch_ratio = 2.0 ** (semitones / 12.0)

    # Target grain size after resampling
    target_grain_size = int(grain_size / pitch_ratio)

    window = np.hanning(grain_size)

    out_chans = []

    for ch in range(num_chans):
        x = data[:, ch]

        # We need an output buffer of same size since we are pitch shifting without time stretching
        out_signal = np.zeros(nsamples)

        for i in range(0, nsamples - grain_size, hop_size):
            grain = x[i : i + grain_size] * window

            # Resample grain
            if target_grain_size != grain_size:
                # Simple linear interpolation for resampling
                orig_indices = np.arange(grain_size)
                new_indices = np.linspace(0, grain_size - 1, target_grain_size)
                resampled = np.interp(new_indices, orig_indices, grain)
            else:
                resampled = grain

            # Apply to output buffer at the original time index
            # This is classic granular synthesis
            max_idx = min(i + len(resampled), nsamples)
            write_len = max_idx - i

            out_signal[i:max_idx] += resampled[:write_len]

        out_chans.append(out_signal)

    # Normalize output to prevent clipping from overlap-add accumulation
    out = np.column_stack(out_chans)
    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
