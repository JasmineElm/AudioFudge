"""DSP module for Mammut Combsplit."""

from pathlib import Path

import numpy as np
import scipy.fft as fft

from .io import read_audio, write_audio
from .mammut_utils import optimize_windowsize
from .utils import normalize_audio


def mammut_combsplit(in_path, block_size=99, num_files=10, out_path=None):
    """
    Splits the FFT spectrum of the input file into multiple files
    using a comb pattern based on block_size.
    """
    data, sr = read_audio(in_path)
    num_samples, num_channels = data.shape

    fft_size = optimize_windowsize(num_samples)

    # Perform RFFT for each channel
    spectra = []
    for ch in range(num_channels):
        padded_data = np.zeros(fft_size, dtype=np.float32)
        padded_data[:num_samples] = data[:, ch]
        spectra.append(fft.rfft(padded_data))

    N_bins = len(spectra[0])

    # Determine output paths
    path_obj = Path(in_path)
    parent_dir = path_obj.parent
    base_name = path_obj.stem
    ext = path_obj.suffix

    # Ret channel logic: ((i // block_size) % num_files) == file_idx
    for file_idx in range(num_files):
        out_channels = []
        for ch in range(num_channels):
            # Create a copy of the spectrum
            spec_copy = spectra[ch].copy()
            # Bins mask to keep
            i_indices = np.arange(N_bins)
            keep_mask = ((i_indices // block_size) % num_files) == file_idx
            spec_copy[~keep_mask] = 0.0

            # IRFFT
            reconstructed = fft.irfft(spec_copy)
            out_channels.append(reconstructed)

        out_samples = np.column_stack(out_channels)
        out_samples = normalize_audio(out_samples)

        out_file_path = parent_dir / f"{base_name}-{file_idx}{ext}"
        write_audio(str(out_file_path), out_samples, sr)
