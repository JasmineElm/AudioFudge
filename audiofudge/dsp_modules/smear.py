"""DSP module for FScape-style Spectral Smearing."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def smear(
    in_path: str,
    out_path: str,
    mode: str = "smear",
    decay_time: float = 1.0,
    dry_apply: str = "none",
    window_size: int = 1024,
    hop_size: int = 256,
) -> None:
    """
    Apply spectral smearing or freezing.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - mode: "smear" or "freeze"
    - decay_time: Decay time in seconds for 60dB drop (for smear mode)
    - dry_apply: "none", "subtract", or "threshold"
    - window_size: STFT window size (default 1024)
    - hop_size: STFT hop size (default 256)
    """
    # Read WAV
    data, sample_rate = read_audio(in_path)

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

    time_per_frame = hop_size / sample_rate

    if mode == "smear":
        if decay_time <= 0:
            decay_factor = 0.0
        else:
            decay_factor = 0.001 ** (time_per_frame / decay_time)
            
        b = np.array([1.0])
        a = np.array([1.0, -decay_factor])
    elif mode != "freeze":
        raise ValueError(f"Unknown mode: {mode}")

    def process_channel(chan_data: np.ndarray) -> np.ndarray:
        # STFT
        freqs, times, Zxx = signal.stft(
            chan_data, fs=sample_rate, nperseg=window_size, noverlap=noverlap
        )
        
        if mode == "smear":
            # Apply IIR filter along the time axis
            Zxx_smeared = signal.lfilter(b, a, Zxx, axis=1)
        else: # freeze
            # Cumulative average over time
            divisor = np.arange(1, Zxx.shape[1] + 1)
            Zxx_smeared = np.cumsum(Zxx, axis=1) / divisor

        if dry_apply == "none":
            Zxx_out = Zxx_smeared
        elif dry_apply == "subtract":
            Zxx_out = Zxx_smeared - Zxx
        elif dry_apply == "threshold":
            mag_smeared = np.abs(Zxx_smeared)
            mag_dry = np.abs(Zxx)
            mag_out = np.maximum(0.0, mag_smeared - mag_dry)
            Zxx_out = mag_out * np.exp(1j * np.angle(Zxx_smeared))
        else:
            raise ValueError(f"Unknown dry_apply: {dry_apply}")

        # ISTFT
        _, output = signal.istft(
            Zxx_out, fs=sample_rate, nperseg=window_size, noverlap=noverlap
        )
        
        return output[: len(chan_data)]

    # Process all channels
    if len(data.shape) > 1:
        processed = np.zeros_like(data)
        for ch in range(data.shape[1]):
            processed[:, ch] = process_channel(data[:, ch])
    else:
        processed = process_channel(data)

    # Normalize
    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    # Write WAV
    if len(processed.shape) == 1:
        processed = processed.reshape(-1, 1)
        
    write_audio(out_path, processed, sample_rate)


def main(
    in_path: str,
    out_path: str,
    mode: str = "smear",
    decay_time: float = 1.0,
    dry_apply: str = "none",
) -> None:
    smear(
        in_path,
        out_path,
        mode=mode,
        decay_time=decay_time,
        dry_apply=dry_apply,
    )
