"""DSP module for Sox Speed."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def sox_speed(in_path, out_path, factor=1.0):
    """
    Varispeed effect (resamples the audio to adjust pitch and speed simultaneously by factor).
    Supports time-varying speed envelopes.
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)
    nchans = data.shape[1]

    # Check if factor is an envelope
    check_factor = parse_envelope(factor, 1, default_val=1.0)

    if check_factor[0] == 1.0 and not isinstance(factor, (list, tuple, str)):
        write_audio(out_path, data, sr)
        return

    # First, parse factor envelope with a dummy count to get the shape/values
    dummy_factor_env = parse_envelope(factor, nsamples, default_val=1.0)
    avg_factor = np.mean(dummy_factor_env)

    new_len = int(nsamples / avg_factor)
    if new_len <= 0:
        new_len = 1

    # Re-evaluate envelope at output length for step integration
    factor_env_out = parse_envelope(factor, new_len, default_val=1.0)
    # Clip speed factor values to avoid division by zero or backward speed
    factor_env_out = np.clip(factor_env_out, 0.01, None)

    # Integrate speed factor to map output samples to input time coordinates
    t_in = np.cumsum(factor_env_out)
    t_in = np.clip(t_in - t_in[0], 0, nsamples - 1)

    import scipy.interpolate

    t_orig = np.arange(nsamples)

    out_channels = []
    for ch in range(nchans):
        f_interp = scipy.interpolate.interp1d(
            t_orig, data[:, ch], kind="cubic", fill_value="extrapolate"
        )
        out_channels.append(f_interp(t_in))

    out_data = np.stack(out_channels, axis=1).astype(np.float32)
    write_audio(out_path, out_data, sr)
