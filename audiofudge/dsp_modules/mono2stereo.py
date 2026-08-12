"""DSP module for FScape-style Pseudo-Stereo Synthesis."""

import numpy as np
from scipy import signal

from .io import read_audio, write_audio


def mono2stereo(
    in_path: str,
    out_path: str,
    hi_depth_db: float = 7.5,
    lo_depth_db: float = 3.0,
    bandwidth_hz: float = 92.0,
    phase_mod: bool = True,
    phase_mod_freq: float = 0.66,
    gain_db: float = 0.0,
    window_size: int = 2048,
    hop_size: int = 512,
) -> None:
    """
    Creates a synthetic, wide stereo image from a mono source by modulating
    amplitude (panning) differentially across frequency bands.

    Parameters:
    - in_path: Input WAV file
    - out_path: Output WAV file
    - hi_depth_db: High frequency stereo depth (dB)
    - lo_depth_db: Low frequency stereo depth (dB)
    - bandwidth_hz: Controls frequency of alternating panning across the spectrum
    - phase_mod: Enable LFO phase motion
    - phase_mod_freq: LFO frequency in Hz
    - gain_db: Total gain adjustment
    - window_size: STFT window size
    - hop_size: STFT hop size
    """
    data, sr = read_audio(in_path)
    if len(data) == 0:
        write_audio(out_path, np.zeros((0, 2)), sr)
        return

    if len(data.shape) > 1 and data.shape[1] > 1:
        data = data[:, 0]
    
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

    f, t, Zxx = signal.stft(
        data[:, 0], fs=sr, nperseg=window_size, noverlap=noverlap
    )
    
    n_freqs = Zxx.shape[0]
    n_frames = Zxx.shape[1]
    
    hiFreqRef = 16000.0
    freqs = f
    depth_factor = lo_depth_db + (hi_depth_db - lo_depth_db) * (freqs / hiFreqRef)
    
    freq_phase = (freqs / bandwidth_hz) % 1.0
    
    if phase_mod:
        phase_offset = (t * phase_mod_freq) % 1.0
    else:
        phase_offset = np.zeros(n_frames)
        
    total_phase = freq_phase[:, np.newaxis] + phase_offset[np.newaxis, :]
    
    val = np.sin(np.pi * total_phase)
    val = (val * val - 0.5) * depth_factor[:, np.newaxis]
    
    depth = 10 ** (val / 20.0)
    
    Mag = np.abs(Zxx)
    Phase = np.angle(Zxx)
    
    depth[0, :] = 1.0
    
    Mag_L = Mag * gain * depth
    Mag_R = Mag * gain / depth
    
    Zxx_L = Mag_L * np.exp(1j * Phase)
    Zxx_R = Mag_R * np.exp(1j * Phase)
    
    _, output_L = signal.istft(
        Zxx_L, fs=sr, nperseg=window_size, noverlap=noverlap
    )
    _, output_R = signal.istft(
        Zxx_R, fs=sr, nperseg=window_size, noverlap=noverlap
    )
    
    out_len = min(len(output_L), len(output_R), len(data))
    stereo_data = np.column_stack([output_L[:out_len], output_R[:out_len]])

    max_val = np.max(np.abs(stereo_data))
    if max_val > 0:
        stereo_data = stereo_data / (max_val * 1.05)

    write_audio(out_path, stereo_data, sr)
