"""DSP module for FScape-style Percussion (Cepstral lifting / Minimum Phase)."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def percussion(
    in_path: str,
    out_path: str,
    causal_weight: float = 2.0,
    anticausal_weight: float = 0.0,
    dc_weight: float = 1.0,
    nyquist_weight: float = 1.0,
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Generalized cepstrum lifter to manipulate phase (e.g. minimum-phase transformation).

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - causal_weight: Weight for positive quefrencies
    - anticausal_weight: Weight for negative quefrencies
    - dc_weight: Weight for DC quefrency
    - nyquist_weight: Weight for Nyquist quefrency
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

    processed = np.zeros_like(data)

    for ch in range(channels):
        _, _, Zxx = signal.stft(
            data[:, ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        n_freqs = Zxx.shape[0]
        
        # Calculate complex log spectrum
        log_mag = np.log(np.maximum(np.abs(Zxx), 1e-24))
        phase = np.angle(Zxx)
        
        # Construct full Hermitian symmetric spectrum
        full_log_mag = np.concatenate([log_mag, log_mag[-2:0:-1, :]], axis=0)
        full_phase = np.concatenate([phase, -phase[-2:0:-1, :]], axis=0)
        
        full_complex = full_log_mag + 1j * full_phase
        
        # Inverse FFT to get real cepstrum
        ceps = np.fft.ifft(full_complex, axis=0).real
        
        # Apply weights to the cepstrum
        ceps[0, :] *= dc_weight
        if n_freqs > 1:
            ceps[1:n_freqs-1, :] *= causal_weight
            ceps[n_freqs-1, :] *= nyquist_weight
            ceps[n_freqs:, :] *= anticausal_weight
            
        # Forward FFT back to complex log spectrum
        mixed_complex = np.fft.fft(ceps, axis=0)
        
        # Reconstruct complex spectrum
        Mag = np.exp(mixed_complex.real)
        Phase = mixed_complex.imag
        
        Zxx_out = Mag[:n_freqs, :] * np.exp(1j * Phase[:n_freqs, :])
        
        _, output = signal.istft(
            Zxx_out, fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        out_len = min(len(output), len(data))
        processed[:out_len, ch] = output[:out_len]

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    write_audio(out_path, processed, sr)
