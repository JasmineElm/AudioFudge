"""DSP module for Crusher."""

import numpy as np

from .io import read_audio, write_audio


def crusher(in_path, out_path, normfreq=0.1, bits=8.0):
    """
    Sample and hold bitcrusher.

    Parameters:
    - normfreq: The normalized frequency of the sample and hold (0.0 to 1.0)
    - bits: The bit depth to quantize to
    """
    data, sr = read_audio(in_path)
    normfreq = float(normfreq)
    bits = float(bits)
    # Clip parameters to safe ranges
    normfreq = np.clip(normfreq, 0.0001, 1.0)
    bits = np.clip(bits, 1.0, 32.0)

    step = 1.0 / (2.0**bits)
    nsamples = len(data)

    # Vectorized S&H and Quantization
    # Calculate the cumulative wraps of the phasor
    wraps = np.floor(np.arange(1, nsamples + 1) * normfreq).astype(int)

    # Find the indices where the wraps increment (i.e. where phasor >= 1.0 triggers)
    _, unique_indices = np.unique(wraps, return_index=True)

    # Quantize the entire signal
    quantized_data = step * np.floor(data / step + 0.5)

    # Array to store the 'held' values for each wrap level
    # Index 0 corresponds to wraps=0 (initial state before first wrap, which is 0)
    num_chans = data.shape[1] if data.ndim > 1 else 1
    held_values = np.zeros((len(unique_indices), num_chans), dtype=np.float32)

    # Fill held values for wraps >= 1
    if len(unique_indices) > 1:
        if data.ndim == 1:
            held_values[1:] = quantized_data[unique_indices[1:]][:, np.newaxis]
        else:
            held_values[1:] = quantized_data[unique_indices[1:]]

    # Map the wraps array to the held values to create the final sampled and held signal
    output = held_values[wraps]

    if data.ndim == 1:
        output = output.flatten()

    # Clip just in case quantization pushed it slightly over
    output = np.clip(output, -1.0, 1.0)

    write_audio(out_path, output, sr)
