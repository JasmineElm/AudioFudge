"""DSP module for FScape-style Spectral Convolution."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def spectral_convolve(
    in_path: str,
    modulator_path: str,
    out_path: str,
    mode: str = "circular",
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Performs convolution along the frequency axis of the STFT.

    Parameters:
    - in_path: Main input WAV file
    - modulator_path: Modulator input WAV file
    - out_path: Output WAV file
    - mode: 'multiply', 'circular', or 'expand'
    - window_size: STFT window size
    - hop_size: STFT hop size
    """
    data1, sr = read_audio(in_path)
    data2, _ = read_audio(modulator_path)
    
    if len(data1) == 0 or len(data2) == 0:
        write_audio(out_path, np.zeros((0, 1)), sr)
        return

    channels1 = 1 if len(data1.shape) == 1 else data1.shape[1]
    if len(data1.shape) == 1:
        data1 = data1.reshape(-1, 1)
        
    channels2 = 1 if len(data2.shape) == 1 else data2.shape[1]
    if len(data2.shape) == 1:
        data2 = data2.reshape(-1, 1)

    window_size = int(window_size)
    hop_size = int(hop_size)

    if len(data1) < window_size:
        window_size = len(data1)
    if len(data2) < window_size:
        window_size = len(data2)

    noverlap = window_size - hop_size
    if noverlap >= window_size:
        noverlap = window_size - 1
    elif noverlap < 0:
        noverlap = 0

    processed_channels = []
    
    for ch in range(channels1):
        mod_ch = ch % channels2
        
        _, _, Zxx1 = signal.stft(
            data1[:, ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )
        _, _, Zxx2 = signal.stft(
            data2[:, mod_ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        # Match number of frames
        min_frames = min(Zxx1.shape[1], Zxx2.shape[1])
        Zxx1 = Zxx1[:, :min_frames]
        Zxx2 = Zxx2[:, :min_frames]
        
        n_freqs = Zxx1.shape[0]
        
        if mode == "multiply":
            Zxx_out = Zxx1 * Zxx2
            out_window = window_size
            out_noverlap = noverlap
        elif mode == "expand":
            pad_len = (n_freqs * 2) - 1
            dest_bins = int(2 ** np.ceil(np.log2(pad_len - 1))) + 1
            
            ceps1 = np.fft.fft(Zxx1, n=dest_bins - 1, axis=0)
            ceps2 = np.fft.fft(Zxx2, n=dest_bins - 1, axis=0)
            Zxx_out_tmp = np.fft.ifft(ceps1 * ceps2, n=dest_bins - 1, axis=0)
            
            # append Nyquist bin
            Zxx_out = np.vstack((Zxx_out_tmp, np.zeros((1, min_frames), dtype=complex)))
            
            out_window = (dest_bins - 1) * 2
            out_hop = hop_size * (dest_bins - 1) // (n_freqs - 1)
            out_noverlap = out_window - out_hop
        else: # circular
            dest_bins = n_freqs
            ceps1 = np.fft.fft(Zxx1, n=dest_bins - 1, axis=0)
            ceps2 = np.fft.fft(Zxx2, n=dest_bins - 1, axis=0)
            Zxx_out_tmp = np.fft.ifft(ceps1 * ceps2, n=dest_bins - 1, axis=0)
            
            # append Nyquist bin
            Zxx_out = np.vstack((Zxx_out_tmp, np.zeros((1, min_frames), dtype=complex)))
            
            out_window = window_size
            out_noverlap = noverlap
            
        _, output = signal.istft(
            Zxx_out, fs=sr, nperseg=out_window, noverlap=out_noverlap
        )
        
        processed_channels.append(output)

    min_len = min(len(c) for c in processed_channels)
    processed = np.zeros((min_len, channels1))
    for ch in range(channels1):
        processed[:, ch] = processed_channels[ch][:min_len]

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    write_audio(out_path, processed, sr)
