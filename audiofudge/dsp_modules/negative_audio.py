"""DSP module for Negative Audio."""

from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

from .io import read_audio, write_audio
from .utils import ensure_mono


def _create_negative_waveform_core(input_signal):
    """Create a negative waveform by mapping x(t) to 1 - x(t)."""
    max_abs = np.max(np.abs(input_signal))
    if max_abs == 0:
        return input_signal
    signal = input_signal / max_abs
    output = 1 - signal
    output = np.clip(output, -1, 1)
    output = output * max_abs
    return output


def smooth_signal(signal, fs, cutoff_hz=20):
    """Apply low-pass filter to smooth a signal."""
    nyquist = fs / 2
    sos = butter(4, cutoff_hz / nyquist, btype="low", output="sos")
    return sosfiltfilt(sos, np.abs(signal))


def sidechain_compressor(
    input_signal,
    control_signal,
    fs,
    threshold=0.2,
    ratio=10.0,
    attack_ms=5,
    release_ms=50,
):
    """Apply sidechain compression using control signal."""
    # Use absolute control signal without normalization
    control = np.abs(control_signal)

    # Amplify control signal for stronger effect
    control = control * 10.0

    # Smooth control signal
    control = smooth_signal(control, fs, cutoff_hz=100)

    # Initialize gain
    gain = np.ones_like(input_signal)

    # Attack and release coefficients
    attack_coeff = np.exp(-1.0 / (attack_ms * fs / 1000))
    release_coeff = np.exp(-1.0 / (release_ms * fs / 1000))
    envelope = 0

    # Compute gain reduction
    for i in range(len(control)):
        if control[i] > threshold:
            target_gain = 1 - (control[i] - threshold) / ratio
            target_gain = max(target_gain, 0.01)  # Allow deep reduction
        else:
            target_gain = 1.0

        # Smooth gain
        if target_gain < envelope:
            coeff = attack_coeff
        else:
            coeff = release_coeff
        envelope = coeff * envelope + (1 - coeff) * target_gain
        gain[i] = envelope

    # Apply gain to input
    output = input_signal * gain

    # Normalize output to match input RMS
    input_rms = np.sqrt(np.mean(input_signal**2))
    output_rms = np.sqrt(np.mean(output**2))
    if output_rms > 0:
        output = output * (input_rms / output_rms)

    return output, gain, control


def main():
    input_file = "input.wav"
    negative_output_file = "negative_output.wav"
    compressed_output_file = "compressed_output.wav"

    # Load input WAV
    if not Path(input_file).exists():
        return
    input_signal, fs = read_audio(input_file)
    if len(input_signal.shape) > 1:
        input_signal = input_signal[:, 0]
    input_signal = input_signal.astype(float) / 32767.0

    # Create negative waveform
    negative_signal = _create_negative_waveform_core(input_signal)

    # Apply sidechain compression using negative signal as control
    compressed_signal, _gain_signal, _control_signal = sidechain_compressor(
        input_signal,
        negative_signal,
        fs,
        threshold=0.2,
        ratio=10.0,
        attack_ms=5,
        release_ms=50,
    )

    # Save outputs
    negative_signal = (negative_signal * 32767).astype(np.int16)
    compressed_signal = (compressed_signal * 32767).astype(np.int16)
    write_audio(negative_output_file, negative_signal, fs)
    write_audio(compressed_output_file, compressed_signal, fs)


def create_negative_waveform(
    in_path,
    out_path,
    threshold=0.2,
    ratio=10.0,
    attack_ms=5,
    release_ms=50,
):
    threshold = float(threshold)
    ratio = float(ratio)
    attack_ms = float(attack_ms)
    release_ms = float(release_ms)

    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    # 1. Create negative waveform
    negative_signal = _create_negative_waveform_core(data)

    # 2. Apply sidechain compression
    processed, _, _ = sidechain_compressor(
        data,
        negative_signal,
        sr,
        threshold=threshold,
        ratio=ratio,
        attack_ms=attack_ms,
        release_ms=release_ms,
    )

    write_audio(out_path, processed.reshape(-1, 1), sr)
