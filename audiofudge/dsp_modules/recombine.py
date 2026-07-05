"""DSP module for Recombine."""

import numpy as np

from .io import read_audio, write_audio


def recombine(
    in_path,
    out_path,
    chunk_size_ms=500,
    seed=None,
    randomize_size=False,
    size_seed=None,
):
    """
    Splits the audio into chunks of `chunk_size_ms` and shuffles/recombines them in a random permutation.
    If randomize_size is True, each chunk size is randomized between 50% and 150% of the chunk-size.
    Seeds can be provided for reproducible shuffling and size randomization.
    """
    data, sr = read_audio(in_path)
    num_samples = data.shape[0]

    chunk_samples_base = int((chunk_size_ms / 1000.0) * sr)
    if chunk_samples_base <= 0:
        write_audio(out_path, data, sr)
        return

    chunks = []
    if randomize_size:
        size_rng = np.random.default_rng(size_seed)
        min_samples = max(1, int(0.5 * chunk_samples_base))
        max_samples = max(2, int(1.5 * chunk_samples_base))
        current_idx = 0
        while current_idx < num_samples:
            sz = int(size_rng.integers(min_samples, max_samples + 1))
            if current_idx + sz >= num_samples:
                chunks.append(data[current_idx:, :])
                break
            else:
                chunks.append(data[current_idx : current_idx + sz, :])
                current_idx += sz
    else:
        num_chunks = num_samples // chunk_samples_base
        if num_chunks <= 1:
            write_audio(out_path, data, sr)
            return

        chunks = [
            data[i * chunk_samples_base : (i + 1) * chunk_samples_base, :]
            for i in range(num_chunks)
        ]

        # Include the remainder chunk if it exists
        remainder = num_samples % chunk_samples_base
        if remainder > 0:
            chunks.append(data[num_chunks * chunk_samples_base :, :])

    if len(chunks) == 0:
        write_audio(out_path, data, sr)
        return

    # Shuffle chunks randomly using a numpy generator
    rng = np.random.default_rng(seed)
    rng.shuffle(chunks)

    # Concatenate back together
    shuffled_data = np.concatenate(chunks, axis=0)
    write_audio(out_path, shuffled_data, sr)
