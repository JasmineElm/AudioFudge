"""DSP module for Clouds Diffuser."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def clouds_diffuser(in_path, out_path, size=4, coefficient=0.5, delay_ms=10.0):
    """
    Mutable Instruments Clouds All-Pass Diffuser stage.
    Series cascade of all-pass filters designed to smear sharp transients.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    # Parse coefficient and delay envelopes
    coeff_env = parse_envelope(coefficient, nsamples, default_val=0.5)
    delay_env = parse_envelope(delay_ms, nsamples, default_val=10.0)

    prime_factors = [1.0, 1.414, 1.732, 2.236, 2.645, 3.162, 3.605, 4.123]

    size = min(int(size), len(prime_factors))

    stages_left = []
    stages_right = []

    max_delay_samples = int((100.0 / 1000.0) * sr)  # up to 100ms

    is_constant = (np.min(coeff_env) == np.max(coeff_env)) and (
        np.min(delay_env) == np.max(delay_env)
    )

    if is_constant:
        g = coeff_env[0]
        d_ms = delay_env[0]

        val_L = np.copy(data[:, 0])
        val_R = np.copy(data[:, 1]) if nchans > 1 else np.copy(data[:, 0])

        for s in range(size):
            d_samples = max(1, int((d_ms * prime_factors[s] / 1000.0) * sr))
            d_samples = min(d_samples, max_delay_samples - 1)

            # Left channel
            ap_in_L = np.copy(val_L)
            for i in range(d_samples, nsamples, d_samples):
                chunk = min(d_samples, nsamples - i)
                ap_in_L[i : i + chunk] -= (
                    g * ap_in_L[i - d_samples : i - d_samples + chunk]
                )

            new_val_L = np.zeros_like(val_L)
            new_val_L[d_samples:] = ap_in_L[:-d_samples]
            new_val_L += g * ap_in_L
            val_L = new_val_L

            # Right channel
            ap_in_R = np.copy(val_R)
            for i in range(d_samples, nsamples, d_samples):
                chunk = min(d_samples, nsamples - i)
                ap_in_R[i : i + chunk] -= (
                    g * ap_in_R[i - d_samples : i - d_samples + chunk]
                )

            new_val_R = np.zeros_like(val_R)
            new_val_R[d_samples:] = ap_in_R[:-d_samples]
            new_val_R += g * ap_in_R
            val_R = new_val_R

        out_left = val_L
        out_right = val_R
    else:
        for s in range(size):
            stages_left.append(np.zeros(max_delay_samples, dtype=np.float32))
            stages_right.append(np.zeros(max_delay_samples, dtype=np.float32))

        write_ptrs = np.zeros(size, dtype=np.int32)

        out_left = np.zeros(nsamples, dtype=np.float32)
        out_right = np.zeros(nsamples, dtype=np.float32)

        for i in range(nsamples):
            g = coeff_env[i]
            d_ms = delay_env[i]

            val_L = data[i, 0]
            val_R = data[i, 1] if nchans > 1 else data[i, 0]

            for s in range(size):
                d_samples = max(1, int((d_ms * prime_factors[s] / 1000.0) * sr))
                d_samples = min(d_samples, max_delay_samples - 1)

                buf_L = stages_left[s]
                r_ptr = (write_ptrs[s] - d_samples) % max_delay_samples
                out_ap_L = buf_L[r_ptr]

                ap_in_L = val_L - g * out_ap_L
                val_L = out_ap_L + g * ap_in_L
                buf_L[write_ptrs[s]] = ap_in_L

                buf_R = stages_right[s]
                out_ap_R = buf_R[r_ptr]

                ap_in_R = val_R - g * out_ap_R
                val_R = out_ap_R + g * ap_in_R
                buf_R[write_ptrs[s]] = ap_in_R

                write_ptrs[s] = (write_ptrs[s] + 1) % max_delay_samples

            out_left[i] = val_L
            out_right[i] = val_R

    out_data = np.stack([out_left, out_right], axis=1)
    write_audio(out_path, out_data, sr)
