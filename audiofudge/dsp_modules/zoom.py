"""DSP module for FScape-style Zoom (Spectral decimation)."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def zoom(
    in_path: str,
    out_path: str,
    factor: int = 4,
    target_freq: float = 16000.0,
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Spectral cropping and decimation. 

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - factor: Zoom factor (e.g., 2, 4, 8)
    - target_freq: Frequency to center the zoom on
    - window_size: STFT window size
    - hop_size: STFT hop size
    """
    data, sr = read_audio(in_path)
    if len(data) == 0:
        write_audio(out_path, np.zeros((0, 1)), sr)
        return

    channels = 1 if len(data.shape) == 1 else data.shape[1]
    if len(data.shape) == 1:
        data = data.reshape(-1, 1)

    window_size = int(window_size)
    hop_size = int(hop_size)

    if len(data) < window_size:
        window_size = len(data)

    noverlap = window_size - hop_size
    if noverlap >= window_size:
        noverlap = window_size - 1
    elif noverlap < 0:
        noverlap = 0

    factor = int(factor)
    if factor < 1:
        factor = 1

    out_window = window_size // factor
    out_hop = hop_size // factor
    out_noverlap = out_window - out_hop

    processed_channels = []

    for ch in range(channels):
        _, freqs, Zxx = signal.stft(
            data[:, ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        n_freqs = len(freqs)
        dest_freqs = (n_freqs - 1) // factor + 1
        
        freq_spacing = sr / window_size
        target_bin = int(round(target_freq / freq_spacing))
        
        start_bin = target_bin - (dest_freqs // 2)
        
        if start_bin < 0:
            start_bin = 0
        elif start_bin + dest_freqs > n_freqs:
            start_bin = n_freqs - dest_freqs
            
        Zxx_out = Zxx[start_bin : start_bin + dest_freqs, :]
        
        _, output = signal.istft(
            Zxx_out, fs=sr, nperseg=out_window, noverlap=out_noverlap
        )
        
        processed_channels.append(output)

    min_len = min(len(c) for c in processed_channels)
    processed = np.zeros((min_len, channels))
    for ch in range(channels):
        processed[:, ch] = processed_channels[ch][:min_len]

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    write_audio(out_path, processed, sr)
