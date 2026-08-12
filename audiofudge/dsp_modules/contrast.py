"""DSP module for FScape-style Contrast (Spectral peak exaggeration)."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def contrast(
    in_path: str,
    out_path: str,
    contrast_db: float = 24.0,
    max_boost_db: float = 36.0,
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Exaggerates the differences between spectral peaks and valleys.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - contrast_db: Strength of the contrast exaggeration
    - max_boost_db: Maximum allowed gain boost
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

    exp = (10 ** (contrast_db / 20.0)) - 1.0
    max_gain = 10 ** (max_boost_db / 20.0)

    processed = np.zeros_like(data)

    for ch in range(channels):
        _, _, Zxx = signal.stft(
            data[:, ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        Mag = np.abs(Zxx)
        n_freqs = Mag.shape[0]
        
        # full_fft_size = (n_freqs - 1) * 2
        win_size = n_freqs - 1
        win_half = win_size // 2
        
        # Zero-phase blackman window for smoothing
        win = np.blackman(win_size)
        
        target_gain = np.ones(n_freqs)
        
        for t in range(Mag.shape[1]):
            mag_frame = Mag[:, t]
            
            prev_mag = mag_frame[:-2]
            next_mag = mag_frame[2:]
            curr_mag = mag_frame[1:-1]
            
            f2 = prev_mag + next_mag
            
            # Avoid division by zero
            mask_f2_pos = f2 > 0
            ratio = np.ones_like(curr_mag)
            ratio[mask_f2_pos] = 2.0 * curr_mag[mask_f2_pos] / f2[mask_f2_pos]
            
            gains = np.ones_like(curr_mag)
            gains[mask_f2_pos] = np.minimum(max_gain, ratio[mask_f2_pos] ** exp)
            
            mask_f2_zero = ~mask_f2_pos
            mask_curr_pos = curr_mag > 0
            gains[mask_f2_zero & mask_curr_pos] = max_gain
            
            target_gain[1:-1] = gains
            
            # Symmetrize for real IFFT
            full_gain = np.concatenate([target_gain, target_gain[-2:0:-1]])
            
            # IFFT
            impulse = np.fft.ifft(full_gain).real
            
            # Zero-phase windowing
            smoothed_impulse = np.zeros_like(impulse)
            smoothed_impulse[:win_half] = impulse[:win_half] * win[win_half : win_half * 2]
            smoothed_impulse[-win_half:] = impulse[-win_half:] * win[:win_half]
            
            # FFT back
            smoothed_gain = np.fft.fft(smoothed_impulse).real[:n_freqs]
            
            Mag[:, t] = mag_frame * smoothed_gain
            
        Zxx_out = Mag * np.exp(1j * np.angle(Zxx))

        _, output = signal.istft(
            Zxx_out, fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        out_len = min(len(output), len(data))
        processed[:out_len, ch] = output[:out_len]

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    write_audio(out_path, processed, sr)
