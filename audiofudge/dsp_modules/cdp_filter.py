"""DSP module for CDP Filter."""

import numpy as np

from .io import read_audio, write_audio
from .librosa_mock import istft, stft
from .utils import normalize_audio


def cdp_filter(
    in_path: str,
    out_path: str,
    filter_type: str = "bandpass",
    start_hz: float = 200.0,
    end_hz: float = 2000.0,
    fft_size: int = 2048,
) -> None:
    """
    Sweeping spectral filter.

    Args:
        in_path: Path to the input audio file.
        out_path: Path to the output audio file.
        filter_type: Type of filter ('bandpass' or 'notch').
        start_hz: Starting center frequency in Hz.
        end_hz: Ending center frequency in Hz.
        fft_size: FFT window size.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    hop_length = fft_size // 4

    # Calculate frequencies for each bin
    freqs = np.linspace(0, sr / 2, fft_size // 2 + 1)
    bandwidth_hz = 500.0  # Fixed bandwidth for simplicity, can be a parameter

    out_chans = []

    for ch in range(num_chans):
        x = data[:, ch]

        S = stft(x, n_fft=fft_size, hop_length=hop_length)
        mag = np.abs(S)
        phase = np.angle(S)

        _num_bins, num_frames = mag.shape

        # Create sweeping center frequencies
        center_freqs = np.linspace(start_hz, end_hz, num_frames)

        mag_filtered = np.zeros_like(mag)

        for frame_idx in range(num_frames):
            fc = center_freqs[frame_idx]

            # Create a simple spectral mask
            lower_bound = fc - (bandwidth_hz / 2)
            upper_bound = fc + (bandwidth_hz / 2)

            # Find bins within the bandwidth
            mask = (freqs >= lower_bound) & (freqs <= upper_bound)

            if filter_type == "notch":
                mask = ~mask

            # Apply mask with a bit of smoothing (not a strict brick wall if we wanted, but boolean is fine here)
            mag_filtered[:, frame_idx] = mag[:, frame_idx] * mask

        S_mod = mag_filtered * np.exp(1j * phase)
        out_signal = istft(S_mod, hop_length=hop_length, length=nsamples)
        out_chans.append(out_signal)

    out = np.column_stack(out_chans)

    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
