"""DSP module for Auto Tune."""

import numpy as np

from . import librosa_mock as librosa
from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _autotune_core(
    input_signal,
    sample_rate=44100,
    scale="chromatic",
    depth=1.0,
    correction_window=20,
) -> np.ndarray:
    """
    Apply an auto-tune effect using librosa.pyin with frame-based pitch correction.

    Args:
        input_signal: Input audio array (mono, normalized to ±1)
        sample_rate: Sample rate in Hz (default 44100)
        scale: Pitch scale ('chromatic', 'major', 'minor') - notes to snap to
        depth: Correction strength (0–1, 0=no correction, 1=full snap, default 1.0 = hard tune)
        visualize: If True, generates a pitch correction graph.
        correction_window: Number of frames per correction block (smooths correction).

    Returns:
        Output audio array with auto-tune effect applied
    """
    # Ensure input is float64 and normalized
    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)
    depth_env = parse_envelope(depth, len(signal), default_val=1.0)

    # Estimate pitch using pyin
    pitches, voiced_flag, _ = librosa.pyin(signal, fmin=50, fmax=2000, sr=sample_rate)

    # Define pitch scale (MIDI notes)
    if scale == "chromatic":
        valid_notes = np.arange(0, 128)
    elif scale == "major":
        valid_notes = np.array([0, 2, 4, 5, 7, 9, 11])
        valid_notes = np.tile(valid_notes, 10) + np.repeat(np.arange(-4, 6) * 12, 7)
    elif scale == "minor":
        valid_notes = np.array([0, 2, 3, 5, 7, 8, 10])
        valid_notes = np.tile(valid_notes, 10) + np.repeat(np.arange(-4, 6) * 12, 7)
    else:
        raise ValueError("Scale must be 'chromatic', 'major', 'minor'")

    # Compute dominant pitch shift
    shifts: list[float] = []
    for pitch, voiced in zip(pitches, voiced_flag):
        if voiced and not np.isnan(pitch):
            midi_note = 69 + 12 * np.log2(pitch / 440.0)
            nearest_note = valid_notes[np.argmin(np.abs(valid_notes - midi_note))]
            shifts.append((nearest_note - midi_note) * depth_env[len(shifts)])

    avg_shift: float = 0.0
    if len(shifts) > 0:
        avg_shift = float(np.median(shifts))

    # Apply pitch shift to the full signal
    processed_signal = librosa.effects.pitch_shift(
        signal, sr=sample_rate, n_steps=avg_shift
    )

    # Normalize output
    processed_signal = normalize_audio(processed_signal)

    return np.asarray(processed_signal)


# Test it


def autotune(
    in_path,
    out_path,
    sample_rate=44100,
    scale="chromatic",
    depth=1.0,
    correction_window=20,
):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    # Call core
    processed = _autotune_core(
        data,
        sample_rate=44100,
        scale="chromatic",
        depth=1.0,
        correction_window=20,
    )

    write_audio(out_path, processed.reshape(-1, 1), sr)
