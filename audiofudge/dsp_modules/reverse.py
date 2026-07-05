"""DSP module for Reverse."""

from .io import read_audio, write_audio


def reverse(in_path, out_path):
    """
    Reverses the audio samples in time.
    """
    data, sr = read_audio(in_path)
    reversed_data = data[::-1, :]
    write_audio(out_path, reversed_data, sr)
