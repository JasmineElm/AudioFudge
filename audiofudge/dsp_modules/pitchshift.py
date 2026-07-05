"""DSP module for Pitchshift."""

from .pvoc import phase_vocoder


def pitchshift(in_path, out_path, shift=0.0):
    """
    Shifts the pitch of the audio file in semitones while preserving its duration.
    """
    phase_vocoder(in_path, out_path, stretch=1.0, shift=shift)
