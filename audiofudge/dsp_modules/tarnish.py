"""DSP module for FScape-style Tarnish (Harmonic Isolator)."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def tarnish(
    in_path: str,
    out_path: str,
    lo_freq: float = 100.0,
    hi_freq: float = 3000.0,
    mode: str = "overtones",
    residual: bool = False,
    min_phase: bool = True,
    window_size: int = 1024,
    hop_size: int = 256,
) -> None:
    """
    Isolate or remove harmonics dynamically.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - lo_freq: Lower frequency bound in Hz
    - hi_freq: Upper frequency bound in Hz
    - mode: "overtones" or "all"
    - residual: Return the removed parts instead
    - min_phase: Use minimum-phase reconstruction for the filter mask
    - window_size: STFT window size (default 1024)
    - hop_size: STFT hop size (default 256)
    """
    data, sample_rate = read_audio(in_path)

    if len(data) == 0:
        write_audio(out_path, data, sample_rate)
        return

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

    def process_channel(chan_data: np.ndarray) -> np.ndarray:
        freqs, times, Zxx = signal.stft(
            chan_data, fs=sample_rate, nperseg=window_size, noverlap=noverlap
        )
        
        n_freqs = Zxx.shape[0]
        n_times = Zxx.shape[1]
        freq_spacing = nyquist / (n_freqs - 1)
        
        lo_band = int(np.clip(lo_freq / freq_spacing, 0, n_freqs - 1))
        hi_band = int(np.clip(hi_freq / freq_spacing, lo_band, n_freqs - 1))
        
        Zxx_out = np.zeros_like(Zxx)
        
        notch_width = 3
        notch_window = signal.windows.hann(notch_width * 2 + 1)
        
        for t in range(n_times):
            mag = np.abs(Zxx[:, t])
            # Find peaks in the specified range
            if hi_band > lo_band:
                peaks, _ = signal.find_peaks(mag[lo_band:hi_band])
                peaks += lo_band
            else:
                peaks = np.array([])
                
            mask = np.ones(n_freqs)
            
            for p in peaks:
                if mode == "overtones":
                    # Remove harmonics
                    multiplier = 2
                    h = p * multiplier
                    while h < n_freqs:
                        start_idx = max(0, h - notch_width)
                        end_idx = min(n_freqs, h + notch_width + 1)
                        win_start = max(0, notch_width - h)
                        win_end = win_start + (end_idx - start_idx)
                        mask[start_idx:end_idx] *= (1.0 - notch_window[win_start:win_end])
                        multiplier += 1
                        h = p * multiplier
                elif mode == "all":
                    # Remove the peak itself
                    start_idx = max(0, p - notch_width)
                    end_idx = min(n_freqs, p + notch_width + 1)
                    win_start = max(0, notch_width - p)
                    win_end = win_start + (end_idx - start_idx)
                    mask[start_idx:end_idx] *= (1.0 - notch_window[win_start:win_end])
                    
            if residual:
                mask = 1.0 - mask
                
            if min_phase and len(peaks) > 0:
                # Convert mask to minimum phase
                log_mag = np.log(np.maximum(mask, 1e-12))
                full_log_mag = np.concatenate([log_mag, log_mag[-2:0:-1]])
                ceps = np.fft.ifft(full_log_mag)
                
                n = len(ceps)
                folded = np.copy(ceps)
                folded[1:n//2] *= 2.0
                folded[n//2+1:] = 0.0
                
                min_phase_spec = np.exp(np.fft.fft(folded))
                mask_complex = min_phase_spec[:n_freqs]
            else:
                mask_complex = mask.astype(complex)
                
            Zxx_out[:, t] = Zxx[:, t] * mask_complex

        _, output = signal.istft(
            Zxx_out, fs=sample_rate, nperseg=window_size, noverlap=noverlap
        )
        
        return output[: len(chan_data)]

    if len(data.shape) > 1:
        processed = np.zeros_like(data)
        for ch in range(data.shape[1]):
            processed[:, ch] = process_channel(data[:, ch])
    else:
        processed = process_channel(data)

    max_val = np.max(np.abs(processed))
    if max_val > 0:
        processed = processed / (max_val * 1.05)

    if len(processed.shape) == 1:
        processed = processed.reshape(-1, 1)
        
    write_audio(out_path, processed, sample_rate)


def main(
    in_path: str,
    out_path: str,
    lo_freq: float = 100.0,
    hi_freq: float = 3000.0,
    mode: str = "overtones",
    residual: bool = False,
    min_phase: bool = True,
) -> None:
    tarnish(
        in_path,
        out_path,
        lo_freq=lo_freq,
        hi_freq=hi_freq,
        mode=mode,
        residual=residual,
        min_phase=min_phase,
    )
