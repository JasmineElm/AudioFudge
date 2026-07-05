"""DSP module for Mammut Split Real Imag."""

from pathlib import Path

import numpy as np
import scipy.fft as fft

from .io import read_audio, write_audio
from .mammut_utils import optimize_windowsize
from .utils import normalize_audio


def mammut_split_real_imag(in_path, out_path=None):
    """
    Splits the FFT spectrum of the input file into Real-only and Imaginary-only
    components and resynthesizes each to a separate file.
    """
    data, sr = read_audio(in_path)
    num_samples, num_channels = data.shape

    fft_size = optimize_windowsize(num_samples)

    spectra = []
    for ch in range(num_channels):
        padded_data = np.zeros(fft_size, dtype=np.float32)
        padded_data[:num_samples] = data[:, ch]
        spectra.append(fft.rfft(padded_data))

    path_obj = Path(in_path)
    parent_dir = path_obj.parent
    base_name = path_obj.stem
    ext = path_obj.suffix

    # 0 -> Real only, 1 -> Imag only
    for file_idx in (0, 1):
        out_channels = []
        for ch in range(num_channels):
            spec_copy = spectra[ch].copy()
            if file_idx == 0:
                # Real only (zero imag)
                spec_copy = spec_copy.real.astype(complex)
            else:
                # Imag only (zero real)
                spec_copy = (spec_copy.imag * 1j).astype(complex)

            reconstructed = fft.irfft(spec_copy)
            out_channels.append(reconstructed)

        out_samples = np.column_stack(out_channels)
        out_samples = normalize_audio(out_samples)

        out_file_path = parent_dir / f"{base_name}-{file_idx}{ext}"
        write_audio(str(out_file_path), out_samples, sr)
