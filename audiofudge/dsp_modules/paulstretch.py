"""DSP module for Paulstretch."""

import numpy as np
import scipy.fft as fft

from .io import read_audio


def optimize_windowsize(n):
    orig_n = n
    while True:
        n = orig_n
        while (n % 2) == 0:
            n //= 2
        while (n % 3) == 0:
            n //= 3
        while (n % 5) == 0:
            n //= 5
        if n < 2:
            break
        orig_n += 1
    return orig_n


def paulstretch(in_path, out_path, stretch=8.0, window_size_seconds=0.25):
    """
    Performs Paulstretch extreme time stretching on an audio file.
    """
    data, sr = read_audio(in_path)
    num_chans = data.shape[1]

    # Calculate window size in samples
    window_size = int(window_size_seconds * sr)
    if window_size < 16:
        window_size = 16
    window_size = optimize_windowsize(window_size)
    window_size = (window_size // 2) * 2
    half_window_size = window_size // 2

    # Apply ramp fade out on input to avoid click at the very end
    nsamples = len(data)
    end_size = int(sr * 0.05)
    if end_size < 16:
        end_size = 16
    fade_out = np.linspace(1.0, 0.0, end_size, dtype=np.float32)[:, np.newaxis]

    # Make a copy if not writeable to avoid issues
    if not data.flags.writeable:
        data = data.copy()

    data[nsamples - end_size : nsamples] *= fade_out

    # Create Paulstretch window function
    t_grid = np.linspace(-1.0, 1.0, window_size, dtype=np.float32)
    win = (1.0 - t_grid**2.0) ** 1.25

    # Hop size displacement
    displace_pos = half_window_size / stretch

    smp = data.T
    old_windowed_buf = np.zeros((num_chans, window_size), dtype=np.float32)
    start_pos = 0.0

    out_blocks = []

    while start_pos < nsamples:
        istart_pos = int(np.floor(start_pos))

        # Extract frame
        buf = smp[:, istart_pos : istart_pos + window_size]
        if buf.shape[1] < window_size:
            pad_width = window_size - buf.shape[1]
            buf = np.pad(buf, ((0, 0), (0, pad_width)), mode="constant")

        # Apply window
        buf = buf * win

        # FFT (vectorized across channels)
        freqs = fft.rfft(buf, axis=1)
        amplitudes = np.abs(freqs)

        # Randomize phase
        ph = np.random.uniform(0, 2.0 * np.pi, freqs.shape) * 1j
        random_freqs = amplitudes * np.exp(ph)

        # IFFT
        synth_buf = fft.irfft(random_freqs, n=window_size, axis=1)

        # Apply window again
        synth_buf *= win

        # Overlap-add
        output = (
            synth_buf[:, 0:half_window_size]
            + old_windowed_buf[:, half_window_size:window_size]
        )
        old_windowed_buf = synth_buf

        # Clamp to [-1.0, 1.0]
        output = np.clip(output, -1.0, 1.0)

        # Collect output block
        out_blocks.append(output.T)

        start_pos += displace_pos

    from .io import write_audio

    final_output = np.vstack(out_blocks)
    write_audio(out_path, final_output, sr)
