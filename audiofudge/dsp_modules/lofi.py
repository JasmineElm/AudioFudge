"""DSP module for Lofi."""

from pathlib import Path

import numpy as np

from . import librosa_mock as librosa
from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _lofi_core(
    input_signal,
    sample_rate=44100,
    drive=5.0,
    quantize_q=0.3,
    reduced_sample_rate=8000,
    kbps_rate=64,
    mp3_iterations=1,
):
    """
    Apply a lo-fi effect chain to an input signal.

    Args:
        input_signal: Input audio array (mono, normalized to ±1)
        sample_rate: Input/output sample rate in Hz (default 44100)
        drive: Overdrive gain factor (e.g., 5.0 = strong distortion)
        quantize_q: Quantization step size (e.g., 0.3 = gritty reduction)
        reduced_sample_rate: Temporary sample rate in Hz (e.g., 8000 = lo-fi crunch)
        kbps_rate: Simulated bitrate in kbps (e.g., 64 = muffled loss)
        mp3_iterations: Number of MP3 encode/decode cycles (e.g., 1–100)

    Returns:
        Output audio array with lo-fi effects applied
    """
    # Ensure input is float64 and normalized
    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)
    total_samples = len(signal)

    # Low-pass filter for anti-aliasing (helper function)
    def apply_antialias(signal, cutoff):
        freqs = np.fft.fftfreq(len(signal), 1 / sample_rate)
        fft = np.fft.fft(signal)
        fft[np.abs(freqs) > cutoff] = 0  # Sharp cutoff
        return np.real(np.fft.ifft(fft))

    reduced_sample_rate = int(reduced_sample_rate)
    kbps_rate = float(kbps_rate)
    mp3_iterations = int(mp3_iterations)
    drive_env = parse_envelope(drive, total_samples, default_val=5.0)
    quantize_q_env = parse_envelope(quantize_q, total_samples, default_val=0.3)

    # Overdrive (Vectorized for envelopes)
    pos_mask = signal > 0
    signal_out = np.zeros_like(signal)
    signal_out[pos_mask] = 1 - np.exp(-signal[pos_mask] * drive_env[pos_mask])
    signal_out[~pos_mask] = -1 + np.exp(signal[~pos_mask] * drive_env[~pos_mask])
    signal = signal_out

    signal = normalize_audio(signal)

    # Quantization
    q_safe = np.maximum(quantize_q_env, 1e-5)
    signal = q_safe * np.round(signal / q_safe)
    signal = normalize_audio(signal)

    # Sample Rate Reducer
    # Anti-alias filter before downsampling
    signal = apply_antialias(signal, reduced_sample_rate / 2)  # Nyquist for target rate

    reduced_signal = librosa.resample(
        signal, orig_sr=sample_rate, target_sr=reduced_sample_rate
    )
    signal = librosa.resample(
        reduced_signal, orig_sr=reduced_sample_rate, target_sr=sample_rate
    )
    signal = signal[:total_samples]  # Trim/pad
    signal = normalize_audio(signal)

    signal = normalize_audio(signal)

    # KBPS Reducer
    kbps_sample_rate = min(11025, int(kbps_rate * 1000 / 32))  # Rough kbps to Hz
    signal = apply_antialias(signal, kbps_sample_rate / 2)  # Anti-alias
    kbps_signal = librosa.resample(
        signal, orig_sr=sample_rate, target_sr=kbps_sample_rate
    )
    signal = librosa.resample(
        kbps_signal, orig_sr=kbps_sample_rate, target_sr=sample_rate
    )
    signal = signal[:total_samples]
    signal = normalize_audio(signal)

    signal = normalize_audio(signal)

    temp_wav = Path("temp.wav")
    if temp_wav.exists():
        temp_wav.unlink()
    temp_mp3 = Path("temp.mp3")
    if temp_mp3.exists():
        temp_mp3.unlink()

    return signal


# Test it


def lofi(
    in_path,
    out_path,
    drive=5.0,
    quantize_q=0.3,
    reduced_sample_rate=8000,
    kbps_rate=64,
    mp3_iterations=1,
):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)
    processed = _lofi_core(
        data,
        sample_rate=sr,
        drive=drive,
        quantize_q=quantize_q,
        reduced_sample_rate=reduced_sample_rate,
        kbps_rate=kbps_rate,
        mp3_iterations=mp3_iterations,
    )
    write_audio(out_path, processed.reshape(-1, 1), sr)
