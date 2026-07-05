"""DSP module for Feedforward."""

from typing import Tuple, Union

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .utils import normalize_audio


def feedforward_delay(
    in_path: str,
    out_path: str,
    delay_ms: Union[float, Tuple[str, float], str] = 10.0,
    wet_dry: Union[float, Tuple[str, float], str] = 0.5,
    normalize: bool = False,
):
    """
    Applies a feed-forward comb filter/delay effect natively in NumPy.
    Delay time and wet/dry mix can be controlled via parameter envelopes.
    This effect is fully vectorized and loads the entire file into memory for speed.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    # Parse envelopes
    env_delay = parse_envelope(delay_ms, nsamples, default_val=10.0)
    env_wetdry = parse_envelope(wet_dry, nsamples, default_val=0.5)

    # Clip wet/dry between 0 and 1
    env_wetdry = np.clip(env_wetdry, 0.0, 1.0)[:, np.newaxis]

    # Convert delay in ms to delay in samples (integer for fast vectorized indexing)
    delay_samples = np.round((env_delay / 1000.0) * sr).astype(np.int64)

    # Calculate integer indices for the delayed signal
    base_indices = np.arange(nsamples, dtype=np.int64)
    read_indices = base_indices - delay_samples

    # Create a mask for indices that fall before the start of the file
    valid_mask = read_indices >= 0

    # Clamp indices to 0 to prevent IndexError (we'll zero out invalid ones later)
    safe_indices = np.maximum(read_indices, 0)

    # Fetch the delayed audio
    delayed_data = data[safe_indices]

    # Zero out audio where the delay time points to before the start of the file
    delayed_data[~valid_mask] = 0.0

    # Crossfade dry and wet signals
    out_data = data * (1.0 - env_wetdry) + delayed_data * env_wetdry

    if normalize:
        out_data = normalize_audio(out_data)

    write_audio(out_path, out_data, sr)
