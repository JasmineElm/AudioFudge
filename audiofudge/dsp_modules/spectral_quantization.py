"""DSP module for Spectral Quantization."""

import numpy as np
import scipy.signal
from scipy.signal import istft, stft

from .io import read_audio, write_audio


def quantize_spectrum_stft(
    in_path, out_path, num_buckets=20, frame_length=2048, hop_length=512
):
    """
    Read a WAV file, quantize its spectrum using STFT, and generate a new WAV file.

    Parameters:
    - in_path: Path to input WAV file
    - out_path: Path to output WAV file
    - num_buckets: Number of frequency buckets
    - frame_length: STFT frame length in samples
    - hop_length: STFT hop length in samples
    """
    # Read the WAV file
    data, sample_rate = read_audio(in_path)

    # Handle stereo by converting to mono
    if len(data.shape) > 1:
        data = np.mean(data, axis=1)
    num_buckets = int(num_buckets)
    frame_length = int(frame_length)
    hop_length = int(hop_length)

    # Compute STFT
    freqs, _times, Zxx = stft(
        data, fs=sample_rate, nperseg=frame_length, noverlap=frame_length - hop_length
    )
    magnitudes = np.abs(Zxx)
    phases = np.angle(Zxx)

    # Define frequency buckets
    max_freq = sample_rate / 2
    bucket_edges = np.linspace(0, max_freq, num_buckets + 1)
    bucket_centers = (bucket_edges[:-1] + bucket_edges[1:]) / 2

    # Quantize spectrum for each frame
    quantized_Zxx = np.zeros_like(Zxx, dtype=complex)
    for t in range(Zxx.shape[1]):  # For each time frame
        for f in range(Zxx.shape[0]):  # For each frequency bin
            freq = freqs[f]
            if freq >= 0:  # Only positive frequencies
                magnitude = magnitudes[f, t]
                phase = phases[f, t]
                if magnitude > 0:  # Only quantize non-zero components
                    bucket_idx = np.argmin(np.abs(bucket_centers - freq))
                    quantized_freq = bucket_centers[bucket_idx]
                    new_f_idx = np.argmin(np.abs(freqs - quantized_freq))
                    if new_f_idx < Zxx.shape[0]:
                        quantized_Zxx[new_f_idx, t] += magnitude * np.exp(1j * phase)

    # Inverse STFT to reconstruct signal
    _, quantized_signal = istft(
        quantized_Zxx,
        fs=sample_rate,
        nperseg=frame_length,
        noverlap=frame_length - hop_length,
    )
    quantized_signal = quantized_signal[: len(data)]  # Trim to original length

    # Sophisticated envelope follower
    # Pre-emphasis
    filtered = scipy.signal.lfilter([1.0, -0.97], [1.0], data)
    original_envelope = np.asarray(filtered)

    # Frame and peak
    if len(original_envelope) < frame_length:
        original_envelope = np.pad(
            original_envelope, (0, frame_length - len(original_envelope))
        )
    num_frames = 1 + int((len(original_envelope) - frame_length) / hop_length)

    item_size = original_envelope.dtype.itemsize
    frames = np.lib.stride_tricks.as_strided(
        original_envelope,
        shape=(frame_length, num_frames),
        strides=(item_size, hop_length * item_size),
    )
    original_envelope = np.max(np.abs(frames), axis=0)  # Peak per frame

    # De-emphasis (smooth decay)
    original_envelope = scipy.signal.lfilter([1.0], [1.0, -0.97], original_envelope)

    # Interpolate envelope to match signal length
    envelope_times = np.arange(0, len(data), hop_length)
    if len(envelope_times) > len(original_envelope):
        envelope_times = envelope_times[: len(original_envelope)]
    elif len(envelope_times) < len(original_envelope):
        original_envelope = original_envelope[: len(envelope_times)]
    envelope_full = np.interp(np.arange(len(data)), envelope_times, original_envelope)

    # Apply envelope to quantized signal
    max_env = np.max(np.abs(quantized_signal))
    if max_env > 0:
        quantized_signal = quantized_signal * (envelope_full / max_env)

    # Normalize to prevent clipping
    max_val = np.max(np.abs(quantized_signal))
    if max_val > 0:
        quantized_signal = quantized_signal / (max_val * 1.1)

    # Write to WAV file
    write_audio(out_path, quantized_signal.reshape(-1, 1), sample_rate)


def main(in_path, out_path, num_buckets=50, frame_length=2048, hop_length=512):
    quantize_spectrum_stft(in_path, out_path, num_buckets, frame_length, hop_length)
