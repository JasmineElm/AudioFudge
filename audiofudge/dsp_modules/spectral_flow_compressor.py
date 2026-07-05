"""DSP module for Spectral Flow Compressor."""

import numpy as np
from scipy import signal

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def spectral_flow_compressor(
    in_path,
    out_path,
    threshold=-20,
    ratio=4.0,
    viscosity=0.1,
    window_size=1024,
    hop_size=256,
):
    """
    Dynamics compressor using spectral energy flow inspired by fluid dynamics.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - threshold: dB threshold (default -20)
    - ratio: Compression ratio (default 4.0)
    - viscosity: Smoothing factor for energy flow (default 0.1)
    - window_size: STFT window size (default 1024)
    - hop_size: STFT hop size (default 256)
    """
    # Read WAV
    data, sample_rate = read_audio(in_path)
    if len(data.shape) > 1:
        data = np.mean(data, axis=1)

    # Handle empty array
    if len(data) == 0:
        write_audio(out_path, data, sample_rate)
        return

    # Sanitize STFT parameters
    window_size = int(window_size)
    hop_size = int(hop_size)

    if len(data) < window_size:
        window_size = len(data)

    noverlap = window_size - hop_size
    if noverlap >= window_size:
        noverlap = window_size - 1
    elif noverlap < 0:
        noverlap = 0

    # STFT
    freqs, times, Zxx = signal.stft(
        data, fs=sample_rate, nperseg=window_size, noverlap=noverlap
    )
    magnitudes = np.abs(Zxx)
    phases = np.angle(Zxx)
    energy = magnitudes**2  # Spectral energy

    n_freqs, n_times = energy.shape
    threshold_env = parse_envelope(threshold, n_times, default_val=-20.0)
    ratio_env = parse_envelope(ratio, n_times, default_val=4.0)
    viscosity_env = parse_envelope(viscosity, n_times, default_val=0.1)

    # Simplified spectral flow (1D per frequency bin)
    n_freqs, n_times = energy.shape
    flow_energy = np.zeros_like(energy)
    flow_energy[:, 0] = energy[:, 0]  # Initial condition

    # Numerical approximation of energy flow
    dt = hop_size / sample_rate  # Time step
    for t in range(1, n_times):
        # Gradient of energy (velocity-like term)
        dE_dt = (energy[:, t] - energy[:, t - 1]) / dt
        # Smoothing term (viscosity)
        smooth = (
            viscosity_env[t]
            * (
                energy[:, t - 1]
                - 2 * energy[:, t]
                + (energy[:, t + 1] if t + 1 < n_times else energy[:, t])
            )
            / (dt**2)
        )
        # Update flow energy
        flow_energy[:, t] = energy[:, t] + dt * (-dE_dt + smooth)
    flow_energy = np.clip(flow_energy, 0, None)  # Ensure non-negative

    # Envelope and gain reduction
    envelope_db = 20 * np.log10(np.maximum(np.sqrt(flow_energy), 1e-10))
    gain_db = np.zeros_like(envelope_db)

    threshold_env_2d = np.broadcast_to(threshold_env[np.newaxis, :], envelope_db.shape)
    ratio_env_2d = np.broadcast_to(ratio_env[np.newaxis, :], envelope_db.shape)

    above_threshold = envelope_db > threshold_env_2d
    gain_db[above_threshold] = (
        threshold_env_2d[above_threshold]
        + (envelope_db[above_threshold] - threshold_env_2d[above_threshold])
        / ratio_env_2d[above_threshold]
        - envelope_db[above_threshold]
    )
    gain_linear = 10 ** (gain_db / 20.0)

    # Apply gain to STFT magnitudes
    compressed_magnitudes = magnitudes * gain_linear

    # Reconstruct signal
    Zxx_compressed = compressed_magnitudes * np.exp(1j * phases)
    _, output = signal.istft(
        Zxx_compressed, fs=sample_rate, nperseg=window_size, noverlap=noverlap
    )
    output = output[: len(data)]  # Trim to original length

    # Normalize
    output = output / (np.max(np.abs(output)) * 1.1)

    # Write WAV
    write_audio(out_path, output.reshape(-1, 1), sample_rate)


def main(in_path, out_path, threshold=-20, ratio=4.0, viscosity=0.8):
    spectral_flow_compressor(
        in_path, out_path, threshold=threshold, ratio=ratio, viscosity=viscosity
    )
