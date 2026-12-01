"""DSP module for Morphfilter."""

from pathlib import Path

import numpy as np
from scipy import fft

from ..logger import echo
from .envelopes import parse_envelope
from .io import read_audio, write_audio


def make_morphfilter_windows(fft_size, block_size):
    """
    Replicates the custom window scaling used in Tom Erbe's morphfilter.
    """
    analysis_win = 0.54 - 0.46 * np.cos(
        2.0 * np.pi * np.arange(fft_size) / (fft_size - 1)
    )
    synthesis_win = analysis_win.copy()

    sum_anal = np.sum(analysis_win)
    anal_factor = 2.0 / sum_anal
    synth_factor = 2.0 / sum_anal

    analysis_win *= anal_factor
    synthesis_win *= synth_factor

    sum_synth = 0.0
    for i in range(0, fft_size, block_size):
        sum_synth += synthesis_win[i] ** 2

    sum_synth = 0.5 / (sum_synth * fft_size)
    synthesis_win *= sum_synth
    return analysis_win.astype(np.float32), synthesis_win.astype(np.float32)


# -----------------------------------------------------------------------------
# 8. Chebyshev Waveshaper
# -----------------------------------------------------------------------------
def morph_filter(
    in_path,
    out_path,
    filter1_file=None,
    filter2_file=None,
    morph=0.5,
    depth=1.0,
    tilt=0.0,
    fft_size=1024,
):
    """
    FFT overlap-add filter that morphs between two filter curves.
    """
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape
    half_fft = fft_size // 2

    def load_filter_curve(file_path):
        if file_path is None or not Path(file_path).exists():
            return np.zeros(half_fft + 1, dtype=np.float32)
        try:
            with Path(file_path).open() as f:
                content = f.read().replace(",", " ").split()
                values = [float(v) for v in content]
            if len(values) == 0:
                return np.zeros(half_fft + 1, dtype=np.float32)
            x_in = np.linspace(0.0, 1.0, len(values))
            x_out = np.linspace(0.0, 1.0, half_fft + 1)
            return np.interp(x_out, x_in, values).astype(np.float32)
        except (OSError, ValueError) as e:
            echo(
                f"Warning: Failed to load filter file {file_path}: {e}. Using flat 0dB.",
                err=True,
            )
            return np.zeros(half_fft + 1, dtype=np.float32)

    f1 = load_filter_curve(filter1_file)
    f2 = load_filter_curve(filter2_file)

    # Initial morph setup
    check_env = parse_envelope(morph, 1, default_val=0.5)
    initial_morph = check_env[0]

    filter_db = depth * (f1 * (1.0 - initial_morph) + f2 * initial_morph)
    filter_spectra = 10.0 ** (filter_db * 0.05)

    tilt_table = np.ones(half_fft + 1, dtype=np.float32)
    if tilt != 0.0:
        tilt_basis = np.log10(half_fft) * 20.0 * 0.5
        for i in range(half_fft + 1):
            if i == 0:
                tilt_table[i] = 10.0 ** (
                    ((np.log10(1) * 20.0) - tilt_basis) * (tilt / tilt_basis)
                )
            else:
                tilt_table[i] = 10.0 ** (
                    ((np.log10(i + 1) * 20.0) - tilt_basis) * (tilt / tilt_basis)
                )

    block_size = fft_size // 4
    analysis_win, synthesis_win = make_morphfilter_windows(fft_size, block_size)

    gain_table = filter_spectra * tilt_table

    pad_width = ((fft_size, fft_size), (0, 0))
    padded_data = np.pad(data, pad_width, mode="constant")

    out_len = len(padded_data)
    out_buffer = np.zeros((out_len, num_chans), dtype=np.float32)

    num_blocks = (out_len - fft_size) // block_size
    morph_env = parse_envelope(morph, num_blocks, default_val=0.5)

    for b in range(num_blocks):
        curr_morph = morph_env[b]
        curr_filter_db = depth * (f1 * (1.0 - curr_morph) + f2 * curr_morph)
        curr_spectra = 10.0 ** (curr_filter_db * 0.05)
        curr_gain = curr_spectra * tilt_table

        start_idx = b * block_size
        end_idx = start_idx + fft_size

        block_in = padded_data[start_idx:end_idx] * analysis_win[:, np.newaxis]
        freqs = fft.rfft(block_in, axis=0)

        gain_table = gain_table * 0.6 + curr_gain * 0.4
        filtered_freqs = freqs * gain_table[:, np.newaxis]

        block_out = fft.irfft(filtered_freqs, n=fft_size, axis=0)
        out_buffer[start_idx:end_idx] += block_out * synthesis_win[:, np.newaxis]

    final_out = out_buffer[fft_size : fft_size + nsamples]
    final_out = np.clip(final_out, -1.0, 1.0)
    write_audio(out_path, final_out, sr)


# -----------------------------------------------------------------------------
# 15. Dynamics Compander
# -----------------------------------------------------------------------------
