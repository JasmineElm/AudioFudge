"""DSP module for FScape-style Shrink (spectral scaling)."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def shrink(
    in_path: str,
    out_path: str,
    mode: str = "shrink",
    factor: int = 2,
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Scale the frequency spectrum (pitch shift without phase vocoder).

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - mode: "shrink" (pitch down) or "expand" (pitch up)
    - factor: Scaling factor (e.g. 2, 4, 8)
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

    processed = np.zeros_like(data)

    for ch in range(channels):
        _, _, Zxx = signal.stft(
            data[:, ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        n_freqs = Zxx.shape[0]
        Zxx_out = np.zeros_like(Zxx)
        
        if factor > 1:
            if mode == "shrink":
                # Resample down by factor
                Z_real = signal.resample_poly(Zxx.real, 1, factor, axis=0)
                Z_imag = signal.resample_poly(Zxx.imag, 1, factor, axis=0)
                
                # Z_real.shape[0] might be slightly different than n_freqs // factor due to padding, but close
                dest_len = min(Z_real.shape[0], n_freqs)
                Zxx_out[:dest_len, :] = Z_real[:dest_len, :] + 1j * Z_imag[:dest_len, :]
                
            elif mode == "expand":
                # Resample up by factor
                Z_real = signal.resample_poly(Zxx.real, factor, 1, axis=0)
                Z_imag = signal.resample_poly(Zxx.imag, factor, 1, axis=0)
                
                # Keep only up to n_freqs (discard frequencies shifted past Nyquist)
                Zxx_out[:, :] = Z_real[:n_freqs, :] + 1j * Z_imag[:n_freqs, :]
        else:
            Zxx_out = Zxx

        _, output = signal.istft(
            Zxx_out, fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        out_len = min(len(output), len(data))
        processed[:out_len, ch] = output[:out_len]

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    write_audio(out_path, processed, sr)
