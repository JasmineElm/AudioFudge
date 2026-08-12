"""DSP module for Cepstral Liftering."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def cepstral_liftering(
    in_path: str,
    out_path: str,
    action: str = "formants",
    lifter_cutoff: int = 50,
    window_size: int = 1024,
    hop_size: int = 256,
) -> None:
    """
    Apply real cepstrum liftering to extract formants or pitch.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - action: "formants" (low-pass lifter) or "pitch" (high-pass lifter)
    - lifter_cutoff: Cutoff in quefrency bins (default 50)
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
    lifter_cutoff = int(lifter_cutoff)

    if len(data) < window_size:
        window_size = len(data)

    noverlap = window_size - hop_size
    if noverlap >= window_size:
        noverlap = window_size - 1
    elif noverlap < 0:
        noverlap = 0

    def process_channel(chan_data: np.ndarray) -> np.ndarray:
        # STFT
        freqs, times, Zxx = signal.stft(
            chan_data, fs=sample_rate, nperseg=window_size, noverlap=noverlap
        )
        magnitudes = np.abs(Zxx)
        phases = np.angle(Zxx)

        # Log magnitude (adding epsilon to avoid log(0))
        log_mag = np.log(magnitudes + 1e-10)

        # Real Cepstrum: Inverse FFT of log magnitude along frequency axis
        cepstrum = np.fft.irfft(log_mag, n=window_size, axis=0)

        # Create Lifter (window in quefrency domain)
        lifter = np.zeros_like(cepstrum)
        
        # Ensure cutoff doesn't exceed window size // 2
        cutoff = min(lifter_cutoff, window_size // 2)

        if action == "formants":
            # Low-pass lifter: keep lower quefrencies
            lifter[:cutoff, :] = 1.0
            if cutoff > 0:
                lifter[-cutoff:, :] = 1.0
        elif action == "pitch":
            # High-pass lifter: keep higher quefrencies
            lifter[cutoff : window_size - cutoff, :] = 1.0
        else:
            raise ValueError(f"Unknown action: {action}. Use 'formants' or 'pitch'.")

        # Apply lifter
        liftered_cepstrum = cepstrum * lifter

        # Go back to frequency domain (log magnitude)
        liftered_log_mag = np.fft.rfft(liftered_cepstrum, n=window_size, axis=0)
        
        # We only need up to the original n_freqs
        n_freqs = magnitudes.shape[0]
        liftered_log_mag = liftered_log_mag[:n_freqs, :]

        # Exponentiate to get magnitude back
        liftered_mag = np.exp(np.real(liftered_log_mag))

        # Reconstruct with original phase
        Zxx_new = liftered_mag * np.exp(1j * phases)

        # ISTFT
        _, output = signal.istft(
            Zxx_new, fs=sample_rate, nperseg=window_size, noverlap=noverlap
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
    action: str = "formants",
    lifter_cutoff: int = 50,
) -> None:
    cepstral_liftering(
        in_path,
        out_path,
        action=action,
        lifter_cutoff=lifter_cutoff,
    )
