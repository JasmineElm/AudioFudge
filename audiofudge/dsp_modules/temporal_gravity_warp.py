"""DSP module for Temporal Gravity Warp."""

import numpy as np

from . import librosa_mock as librosa
from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _temporal_gravity_warp_core(
    input_signal,
    sample_rate=44100,
    gravity_factor=2.0,
    wet_mix=0.5,
):
    """
    Apply a Temporal Gravity Warp effect—time dilation based on amplitude 'mass'.

    Args:
        input_signal: Input audio array (mono, normalized to ±1)
        sample_rate: Sample rate in Hz (default 44100)
        gravity_factor: Strength of time dilation (0–5, default 2.0 = moderate warp)
        wet_mix: Wet signal mix (0–1, default 0.5 = 50% effect)
        visualize: If True, plot waveform and RMS (default False)

    Returns:
        Output audio array with temporal gravity warp applied
    """
    # Ensure input is float64 and normalized
    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)
    total_samples = len(signal)

    # Pre-pad signal for RMS to avoid length mismatch
    frame_size = 2048  # Frame size for RMS—smooth envelope
    hop_size = frame_size // 4  # ~25% overlap—dense RMS
    rms_num_frames = (total_samples + hop_size - 1) // hop_size + 1
    padded_samples = rms_num_frames * hop_size  # Ensure RMS fits
    signal_padded = np.pad(signal, (0, padded_samples - total_samples), mode="constant")

    # Compute RMS envelope
    rms = librosa.feature.rms(
        y=signal_padded, frame_length=frame_size, hop_length=hop_size
    )[0]
    rms_frames = len(rms)

    rms = np.interp(
        np.arange(total_samples), np.linspace(0, total_samples, rms_frames), rms
    )  # Interpolate to exact length
    rms = np.convolve(rms, np.ones(100) / 100, mode="same")  # Smooth RMS

    # Map RMS to speed (time dilation)
    speed = 1.0 / (
        1.0 + gravity_factor * rms
    )  # Louder → slower (e.g., 0.5x), Quieter → faster (e.g., 1.5x)
    speed = np.clip(speed, 0.5, 1.5)  # Limit range—avoid extremes

    # Compute warped time axis
    time_orig = np.arange(total_samples)
    time_warped = np.cumsum(1.0 / speed)  # Cumulative time stretch
    time_warped = time_warped * (
        total_samples / time_warped[-1]
    )  # Normalize to original length

    # Resample signal to warped time—preserve pitch
    output = np.interp(
        time_warped, time_orig, signal
    )  # Linear interpolation—smooth warp

    # Wet/dry mix
    output = signal * (1 - wet_mix) + output * wet_mix

    # Normalize
    output = normalize_audio(output)
    print(
        f"Output range: {np.min(output):.3f} to {np.max(output):.3f}, Wet mix: {wet_mix}, Gravity factor: {gravity_factor}, "
        f"RMS frames: {rms_frames}, RMS range: {np.min(rms):.3f} to {np.max(rms):.3f}, Speed range: {np.min(speed):.3f} to {np.max(speed):.3f}"
    )

    return output


# Test it


def temporal_gravity_warp(
    in_path,
    out_path,
    sample_rate=44100,
    gravity_factor=2.0,
    wet_mix=0.5,
):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    # Call core
    processed = _temporal_gravity_warp_core(
        data,
        sample_rate=44100,
        gravity_factor=2.0,
        wet_mix=0.5,
    )

    write_audio(out_path, processed.reshape(-1, 1), sr)
