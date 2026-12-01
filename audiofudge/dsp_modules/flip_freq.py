"""DSP module for FScape-style Spectral Flip and Shift."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def flip_freq(
    in_path: str,
    out_path: str,
    mid_freq: float = 2000.0,
    shift_freq: float = 0.0,
    flip: bool = True,
    window_size: int = 1024,
    hop_size: int = 256,
) -> None:
    """
    Flip and shift frequencies spectrally.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - mid_freq: Center frequency in Hz (default 2000.0)
    - shift_freq: Post-flip frequency shift in Hz (default 0.0)
    - flip: Whether to flip the spectrum (default True)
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

    window_size = min(window_size, len(data))

    noverlap = window_size - hop_size
    if noverlap >= window_size:
        noverlap = window_size - 1
    elif noverlap < 0:
        noverlap = 0

    nyquist = sample_rate / 2.0
    mid_freq = np.clip(mid_freq, 0.0, nyquist)
    lo_range = max(1.0, mid_freq)
    hi_range = max(1.0, nyquist - mid_freq)
    hi_scaling = lo_range / hi_range
    lo_scaling = hi_range / lo_range

    def process_channel(chan_data: np.ndarray) -> np.ndarray:
        # STFT
        _freqs, _times, Zxx = signal.stft(
            chan_data, fs=sample_rate, nperseg=window_size, noverlap=noverlap
        )

        n_freqs = Zxx.shape[0]
        freq_spacing = nyquist / (n_freqs - 1)
        dest_freqs = np.arange(n_freqs) * freq_spacing

        if flip:
            shifted_dest = dest_freqs - shift_freq
            mask_high = shifted_dest >= mid_freq
            mask_low = ~mask_high

            src_freqs = np.zeros_like(dest_freqs)
            src_freqs[mask_high] = (
                mid_freq - (shifted_dest[mask_high] - mid_freq) * hi_scaling
            )
            src_freqs[mask_low] = (
                mid_freq - shifted_dest[mask_low]
            ) * lo_scaling + mid_freq
            phase_factor = -1.0
        else:
            shifted_dest = dest_freqs + shift_freq
            mask_high = shifted_dest >= mid_freq
            mask_low = ~mask_high

            src_freqs = np.zeros_like(dest_freqs)
            src_freqs[mask_high] = (
                shifted_dest[mask_high] - mid_freq
            ) * lo_scaling + mid_freq
            src_freqs[mask_low] = (
                mid_freq - (mid_freq - shifted_dest[mask_low]) * hi_scaling
            )
            phase_factor = 1.0

        src_bands = src_freqs / freq_spacing

        # Determine out-of-bounds mapping
        valid_mask = (src_bands >= 0) & (src_bands <= n_freqs - 1)
        src_bands = np.clip(src_bands, 0, n_freqs - 1)

        src_floor = np.floor(src_bands).astype(int)
        src_ceil = np.ceil(src_bands).astype(int)

        # Handle case where floor == ceil
        same_mask = src_floor == src_ceil
        src_ceil[same_mask] = np.clip(src_floor[same_mask] + 1, 0, n_freqs - 1)

        weight_ceil = src_bands - src_floor
        weight_floor = 1.0 - weight_ceil

        # We can vectorize the bin mapping over time
        # Zxx shape: (n_freqs, n_times)
        amp_floor = np.abs(Zxx[src_floor, :])
        phase_floor = np.angle(Zxx[src_floor, :])

        amp_ceil = np.abs(Zxx[src_ceil, :])
        phase_ceil = np.angle(Zxx[src_ceil, :])

        # Broadcast weights to match Zxx shape
        w_f = weight_floor[:, np.newaxis]
        w_c = weight_ceil[:, np.newaxis]

        dest_real = (
            amp_floor * np.cos(phase_floor) * w_f + amp_ceil * np.cos(phase_ceil) * w_c
        )
        dest_img = (
            amp_floor * np.sin(phase_floor) * w_f + amp_ceil * np.sin(phase_ceil) * w_c
        )

        amp_out = np.sqrt(dest_real**2 + dest_img**2)
        phase_out = phase_factor * np.arctan2(dest_img, dest_real)

        Zxx_out = amp_out * np.exp(1j * phase_out)

        # Zero out bins that mapped from outside the valid spectrum
        invalid_mask = ~valid_mask
        if np.any(invalid_mask):
            Zxx_out[invalid_mask, :] = 0.0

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
    mid_freq: float = 2000.0,
    shift_freq: float = 0.0,
    flip: bool = True,
) -> None:
    flip_freq(
        in_path,
        out_path,
        mid_freq=mid_freq,
        shift_freq=shift_freq,
        flip=flip,
    )
