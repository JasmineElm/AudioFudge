"""DSP module for FScape-style Mindmachine (Cepstral cross-synthesis)."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def mindmachine(
    in_path1: str,
    in_path2: str,
    out_path: str,
    angle: float = 25.0,
    window_size: int = 1024,
    hop_size: int = 256,
) -> None:
    """
    Morph two audio signals together by interleaving their cepstra.

    Parameters:
    - in_path1: Input WAV file 1
    - in_path2: Input WAV file 2
    - out_path: Output WAV file
    - angle: Shift angle in percent (0-100)
    - window_size: STFT window size (default 1024)
    - hop_size: STFT hop size (default 256)
    """
    data1, sr1 = read_audio(in_path1)
    data2, sr2 = read_audio(in_path2)

    if sr1 != sr2:
        raise ValueError("Input files must have the same sample rate.")

    if len(data1) == 0 or len(data2) == 0:
        write_audio(out_path, np.zeros((0, 1)), sr1)
        return

    # Process up to the shortest length
    min_len = min(len(data1), len(data2))
    data1 = data1[:min_len]
    data2 = data2[:min_len]

    # Ensure matching channels
    channels1 = 1 if len(data1.shape) == 1 else data1.shape[1]
    channels2 = 1 if len(data2.shape) == 1 else data2.shape[1]
    
    max_channels = max(channels1, channels2)
    if channels1 == 1 and max_channels > 1:
        data1 = np.tile(data1.reshape(-1, 1), (1, max_channels))
    if channels2 == 1 and max_channels > 1:
        data2 = np.tile(data2.reshape(-1, 1), (1, max_channels))

    window_size = int(window_size)
    hop_size = int(hop_size)

    if min_len < window_size:
        window_size = min_len

    noverlap = window_size - hop_size
    if noverlap >= window_size:
        noverlap = window_size - 1
    elif noverlap < 0:
        noverlap = 0

    def process_channel(chan_data1: np.ndarray, chan_data2: np.ndarray) -> np.ndarray:
        # STFT of both inputs
        _, _, Zxx1 = signal.stft(
            chan_data1, fs=sr1, nperseg=window_size, noverlap=noverlap
        )
        _, _, Zxx2 = signal.stft(
            chan_data2, fs=sr2, nperseg=window_size, noverlap=noverlap
        )
        
        n_freqs = Zxx1.shape[0]
        n_fft = (n_freqs - 1) * 2
        
        # Calculate complex log spectrum for input 1
        log_mag1 = np.log(np.maximum(np.abs(Zxx1), 1e-24))
        phase1 = np.angle(Zxx1)
        
        # Calculate complex log spectrum for input 2
        log_mag2 = np.log(np.maximum(np.abs(Zxx2), 1e-24))
        phase2 = np.angle(Zxx2)
        
        # Construct full symmetric spectrum
        full_log_mag1 = np.concatenate([log_mag1, log_mag1[-2:0:-1, :]], axis=0)
        full_phase1 = np.concatenate([phase1, -phase1[-2:0:-1, :]], axis=0)
        full_complex1 = full_log_mag1 + 1j * full_phase1
        
        full_log_mag2 = np.concatenate([log_mag2, log_mag2[-2:0:-1, :]], axis=0)
        full_phase2 = np.concatenate([phase2, -phase2[-2:0:-1, :]], axis=0)
        full_complex2 = full_log_mag2 + 1j * full_phase2
        
        # Inverse FFT to get real cepstrum
        ceps1 = np.fft.ifft(full_complex1, axis=0).real
        ceps2 = np.fft.ifft(full_complex2, axis=0).real
        
        # Squared cosine window
        window = np.cos(np.arange(n_fft) * np.pi / n_fft) ** 2
        
        # Calculate shifts
        phase0 = int(angle / 100.0 * n_fft + 0.5) % n_fft
        phase1_shift = (phase0 + n_freqs - 1) % n_fft
        
        win1 = np.roll(window, phase0)[:, None]
        win2 = np.roll(window, phase1_shift)[:, None]
        
        # Mix cepstra
        ceps_mixed = ceps1 * win1 + ceps2 * win2
        
        # Forward FFT back to complex log spectrum
        mixed_complex = np.fft.fft(ceps_mixed, axis=0)
        
        # Reconstruct complex spectrum
        Mag = np.exp(mixed_complex.real)
        Phase = mixed_complex.imag
        
        Zxx_out = Mag[:n_freqs, :] * np.exp(1j * Phase[:n_freqs, :])
        
        # Inverse STFT
        _, output = signal.istft(
            Zxx_out, fs=sr1, nperseg=window_size, noverlap=noverlap
        )
        
        return output[:min_len]

    if max_channels > 1:
        processed = np.zeros_like(data1)
        for ch in range(max_channels):
            processed[:, ch] = process_channel(data1[:, ch], data2[:, ch])
    else:
        processed = process_channel(data1, data2)

    # Normalize
    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    if len(processed.shape) == 1:
        processed = processed.reshape(-1, 1)
        
    write_audio(out_path, processed, sr1)


def main(
    in_path1: str,
    in_path2: str,
    out_path: str,
    angle: float = 25.0,
) -> None:
    mindmachine(
        in_path1,
        in_path2,
        out_path,
        angle=angle,
    )
