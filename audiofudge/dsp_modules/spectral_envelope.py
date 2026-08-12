"""DSP module for FScape-style Spectral Envelope Extraction."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def spectral_envelope(
    in_path: str,
    out_path: str,
    gain_db: float = 0.0,
    invert: bool = False,
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Extracts the spectral envelope (formants) by low-pass filtering the complex cepstrum.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - gain_db: Gain adjustment applied to the envelope
    - invert: If true, inverts the extracted envelope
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

    gain = 10 ** (gain_db / 20.0)

    processed = np.zeros_like(data)

    for ch in range(channels):
        _, _, Zxx = signal.stft(
            data[:, ch], fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        n_freqs = Zxx.shape[0]
        
        # FFT along frequency axis
        fft_size = 2 ** int(np.ceil(np.log2(n_freqs)))
        
        # Transform the complex spectrum to the cepstral domain
        ceps = np.fft.fft(Zxx, n=fft_size, axis=0)
        
        # Low-pass filter the cepstrum. FScape uses cutoff at 0.245
        cutoff = int(fft_size * 0.245)
        
        # Create a Blackman window for smooth cutoff
        win = np.blackman(cutoff * 2 + 1)
        half_win = win[cutoff + 1:]
        
        # Apply filter
        ceps_filtered = np.zeros_like(ceps)
        ceps_filtered[:cutoff] = ceps[:cutoff]
        ceps_filtered[cutoff:cutoff + len(half_win)] = ceps[cutoff:cutoff + len(half_win)] * half_win.reshape(-1, 1)
        
        # Symmetric for negative frequencies
        ceps_filtered[-cutoff:] = ceps[-cutoff:]
        ceps_filtered[-(cutoff + len(half_win)):-cutoff] = ceps[-(cutoff + len(half_win)):-cutoff] * half_win[::-1].reshape(-1, 1)
        
        # IFFT back to frequency domain
        smoothed = np.fft.ifft(ceps_filtered, n=fft_size, axis=0)[:n_freqs, :]
        
        # Extract magnitude (envelope)
        Mag = np.abs(smoothed)
        Mag = Mag * gain
        
        if invert:
            max_mag = np.max(Mag)
            if max_mag > 0:
                Mag = max_mag - Mag
                
        # Phase is explicitly set to 0.0 to create an impulse train tracing the formants
        Zxx_out = Mag
        
        _, output = signal.istft(
            Zxx_out, fs=sr, nperseg=window_size, noverlap=noverlap
        )
        
        out_len = min(len(output), len(data))
        processed[:out_len, ch] = output[:out_len]

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    write_audio(out_path, processed, sr)
