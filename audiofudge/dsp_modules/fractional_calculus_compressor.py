"""DSP module for Fractional Calculus Compressor."""

import numpy as np
import scipy.signal
from scipy.special import gamma

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def generalized_binomial(alpha, max_k):
    """
    Precompute generalized binomial coefficients for fractional alpha.
    """
    coeffs = np.zeros(max_k)
    for k in range(max_k):
        if k > alpha + 1:
            coeffs[k] = 0
        else:
            try:
                result = (
                    (-1) ** k * gamma(alpha + 1) / (gamma(k + 1) * gamma(alpha - k + 1))
                )
                coeffs[k] = result if np.isfinite(result) else 0
            except (OverflowError, ValueError):
                coeffs[k] = 0
    return coeffs


def fractional_derivative(signal_input, alpha, h=1.0):
    """
    Compute fractional derivative using convolution for speed.
    """
    max_k = 50
    coeffs = generalized_binomial(alpha, max_k)
    coeffs = coeffs[::-1]
    padded_signal = np.pad(signal_input, (max_k - 1, 0), mode="constant")
    result = scipy.signal.convolve(padded_signal, coeffs, mode="valid") / (h**alpha)
    return result[: len(signal_input)]


def fractional_compressor(
    in_path,
    out_path,
    threshold=-20,
    ratio=4.0,
    alpha=0.5,
    attack=0.01,
    release=0.1,
    glow=1.0,
):
    """
    Optimized dynamics compressor with enhanced glow effect.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - threshold: dB threshold
    - ratio: Compression ratio
    - alpha: Fractional derivative order (0 to 1)
    - attack: Attack time in seconds
    - release: Release time in seconds
    - glow: Intensity of the ringing effect
    """
    # Read audio
    data, sample_rate = read_audio(in_path)
    if len(data.shape) > 1:
        data = np.mean(data, axis=1)

    n_samples = len(data)
    alpha = float(alpha)
    attack = float(attack)
    release = float(release)
    threshold_env = parse_envelope(threshold, n_samples, default_val=-20.0)
    ratio_env = parse_envelope(ratio, n_samples, default_val=4.0)
    glow_env = parse_envelope(glow, n_samples, default_val=1.0)

    # Convert threshold to linear
    # threshold_linear = 10 ** (threshold / 20.0)

    # Compute envelope using fractional derivative
    abs_signal = np.abs(data)
    envelope = fractional_derivative(abs_signal, alpha, h=1.0 / sample_rate)
    envelope = np.abs(envelope)
    envelope = np.clip(envelope, 0, None)

    # Smooth envelope (attack/release)
    attack_coeff = np.exp(-1.0 / (attack * sample_rate))
    release_coeff = np.exp(-1.0 / (release * sample_rate))
    smoothed_envelope = np.zeros_like(envelope)
    smoothed_envelope[0] = envelope[0]
    for i in range(1, len(envelope)):
        coeff = (
            attack_coeff if envelope[i] > smoothed_envelope[i - 1] else release_coeff
        )
        smoothed_envelope[i] = (
            coeff * smoothed_envelope[i - 1] + (1 - coeff) * envelope[i]
        )

    # Convert envelope to dB
    envelope_db = 20 * np.log10(np.maximum(smoothed_envelope, 1e-10))

    # Compute gain reduction
    gain_db = np.zeros_like(envelope_db)
    above_threshold = envelope_db > threshold_env
    gain_db[above_threshold] = (
        threshold_env[above_threshold]
        + (envelope_db[above_threshold] - threshold_env[above_threshold])
        / ratio_env[above_threshold]
        - envelope_db[above_threshold]
    )
    gain_linear = 10 ** (gain_db / 20.0)

    # Enhanced glow effect
    glow_envelope = fractional_derivative(
        smoothed_envelope, 0.3, h=1.0 / sample_rate
    )  # Higher alpha for ring
    glow_envelope = np.clip(glow_envelope, 0, 0.5)  # Increased range
    glow_factor = 1 + glow_env * glow_envelope  # Multiplicative boost

    # Apply gain with glow
    output = data * gain_linear * glow_factor

    # Normalize
    output = output / (np.max(np.abs(output)) * 1.1)

    # Write WAV
    write_audio(out_path, output.reshape(-1, 1), sample_rate)
