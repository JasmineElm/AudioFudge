"""DSP module for Decimate."""

import numpy as np

from .io import read_audio, write_audio


def decimate(in_path, out_path, depth=16.0, folds=0.0):
    """
    Decimates audio by reducing bit depth and/or sample rate.
    """
    data, sr = read_audio(in_path)
    num_chans = data.shape[1]

    # Sample rate reduction (folds)
    avg_samples = int(2.0**folds)
    nsamples = len(data)
    if avg_samples > 1:
        pad_len = (avg_samples - (nsamples % avg_samples)) % avg_samples
        if pad_len > 0:
            data = np.pad(data, ((0, pad_len), (0, 0)), mode="edge")

        reshaped = data.reshape(-1, avg_samples, num_chans)
        block_means = np.mean(reshaped, axis=1)
        data = np.repeat(block_means, avg_samples, axis=0)[:nsamples]

    # Bit depth reduction (depth) using 16-bit masking
    # short keep_bits_from_16( short input, int keepBits ) {
    #   return (input & (-1 << (16-keepBits)));
    # }
    bit_depth = np.clip(int(np.floor(depth)), 1, 16)
    mask_mix = depth - bit_depth

    def apply_16bit_mask(audio, bits):
        bits = max(1, min(16, bits))
        scaled = np.clip(audio * 32767.0, -32768.0, 32767.0).astype(np.int16)
        mask = np.int16(-1 << (16 - bits))
        masked = scaled & mask
        return masked.astype(np.float32) * (1.0 / 32768.0)

    masked1 = apply_16bit_mask(data, bit_depth)
    masked2 = apply_16bit_mask(data, bit_depth + 1)

    out = masked1 + (masked2 - masked1) * mask_mix

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)


# -----------------------------------------------------------------------------
# 10. Mid/Side Matrix Mixer
# -----------------------------------------------------------------------------
