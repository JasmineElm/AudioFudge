"""DSP module for FScape-style Logarithmic Frequency Mapping."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def log_freq(
    in_path: str,
    out_path: str,
    lo_freq: float = 32.0,
    hi_freq: float = 18000.0,
    rand_phase: bool = False,
    window_size: int = 1024,
    hop_size: int = 256,
) -> None:
    """
    Map frequencies logarithmically.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - lo_freq: Lower frequency bound in Hz (default 32.0)
    - hi_freq: Upper frequency bound in Hz (default 18000.0)
    - rand_phase: Randomize phase (default False)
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

    nyquist = sample_rate / 2.0
    lo_freq = max(1.0, min(lo_freq, nyquist - 1.0))
    hi_freq = max(lo_freq + 1.0, min(hi_freq, nyquist))

    def process_channel(chan_data: np.ndarray) -> np.ndarray:
        # STFT
        freqs, times, Zxx = signal.stft(
            chan_data, fs=sample_rate, nperseg=window_size, noverlap=noverlap
        )
        
        n_freqs = Zxx.shape[0]
        n_times = Zxx.shape[1]
        freq_spacing = nyquist / (n_freqs - 1)
        dest_freqs = np.arange(n_freqs) * freq_spacing
        
        # Avoid log(0)
        safe_dest_freqs = np.maximum(dest_freqs, 1e-10)
        
        exp_lin_factor = (n_freqs - 1) / np.log(hi_freq / lo_freq)
        src_bands = np.log(safe_dest_freqs / lo_freq) * exp_lin_factor + 1.0
        
        # Determine valid bounds mapping
        valid_mask = (src_bands >= 0) & (src_bands <= n_freqs - 1)
        src_bands = np.clip(src_bands, 0, n_freqs - 1)
        
        src_floor = np.floor(src_bands).astype(int)
        src_ceil = np.ceil(src_bands).astype(int)
        
        same_mask = src_floor == src_ceil
        src_ceil[same_mask] = np.clip(src_floor[same_mask] + 1, 0, n_freqs - 1)
        
        weight_ceil = src_bands - src_floor
        weight_floor = 1.0 - weight_ceil
        
        amp_floor = np.abs(Zxx[src_floor, :])
        phase_floor = np.angle(Zxx[src_floor, :])
        
        amp_ceil = np.abs(Zxx[src_ceil, :])
        phase_ceil = np.angle(Zxx[src_ceil, :])
        
        w_f = weight_floor[:, np.newaxis]
        w_c = weight_ceil[:, np.newaxis]
        
        dest_real = amp_floor * np.cos(phase_floor) * w_f + amp_ceil * np.cos(phase_ceil) * w_c
        dest_img = amp_floor * np.sin(phase_floor) * w_f + amp_ceil * np.sin(phase_ceil) * w_c
        
        amp_out = np.sqrt(dest_real**2 + dest_img**2)
        
        if rand_phase:
            phase_out = np.random.uniform(0, 2 * np.pi, size=(n_freqs, n_times))
        else:
            phase_out = np.arctan2(dest_img, dest_real)
        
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
    lo_freq: float = 32.0,
    hi_freq: float = 18000.0,
    rand_phase: bool = False,
) -> None:
    log_freq(
        in_path,
        out_path,
        lo_freq=lo_freq,
        hi_freq=hi_freq,
        rand_phase=rand_phase,
    )
