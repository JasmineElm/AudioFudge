"""DSP module for Convolve."""

import numpy as np
import scipy.fft as fft
import scipy.signal

from . import windows
from .io import read_audio, write_audio
from .sox_utils import _make_firfit_filter
from .utils import normalize_audio


def _process_firfit(in_data, knots, num_taps, sr):
    h = _make_firfit_filter(knots, num_taps, sr)
    out_data = np.zeros_like(in_data)
    for ch in range(in_data.shape[1]):
        out_data[:, ch] = scipy.signal.fftconvolve(in_data[:, ch], h, mode="same")
    return out_data


def _prepare_filter_impulse(filter_path, window_type, size_impulse):
    filt_data, _ = read_audio(filter_path)
    imp_left = np.zeros(size_impulse, dtype=np.float32)
    imp_right = np.zeros(size_impulse, dtype=np.float32)

    filt_len = min(size_impulse, len(filt_data))
    imp_left[:filt_len] = filt_data[:filt_len, 0]
    imp_right[:filt_len] = filt_data[:filt_len, 1 if filt_data.shape[1] > 1 else 0]

    if window_type.upper() != "RECTANGLE":
        win = windows.get_window(window_type, size_impulse)
        imp_left *= win
        imp_right *= win

    return imp_left, imp_right


def _apply_brighten(spectrum_frame):
    two_over_half = 64.0 / (len(spectrum_frame) - 1)
    for band in range(len(spectrum_frame)):
        spectrum_frame[band] *= band * two_over_half
    return spectrum_frame


def _process_convolution_blocks(in_data, fft_imp_L, fft_imp_R, size_impulse, size_fft):
    num_blocks = (len(in_data) + size_impulse - 1) // size_impulse
    overlap_left = np.zeros(size_impulse - 1, dtype=np.float32)
    overlap_right = np.zeros(size_impulse - 1, dtype=np.float32)
    out_left = np.zeros(len(in_data) + size_impulse, dtype=np.float32)
    out_right = np.zeros(len(in_data) + size_impulse, dtype=np.float32)

    for block_idx in range(num_blocks):
        start_samp = block_idx * size_impulse
        end_samp = start_samp + size_impulse
        chunk = in_data[start_samp:end_samp]
        chunk_len = len(chunk)

        in_block_L = np.zeros(size_impulse, dtype=np.float32)
        in_block_R = np.zeros(size_impulse, dtype=np.float32)
        in_block_L[:chunk_len] = chunk[:, 0]
        in_block_R[:chunk_len] = chunk[:, 1 if in_data.shape[1] > 1 else 0]

        conv_L = fft.irfft(fft.rfft(in_block_L, n=size_fft) * fft_imp_L, n=size_fft)
        conv_R = fft.irfft(fft.rfft(in_block_R, n=size_fft) * fft_imp_R, n=size_fft)

        out_L_block = conv_L[:size_impulse].copy()
        out_R_block = conv_R[:size_impulse].copy()
        out_L_block[: size_impulse - 1] += overlap_left
        out_R_block[: size_impulse - 1] += overlap_right

        overlap_left[:] = conv_L[size_impulse : 2 * size_impulse - 1]
        overlap_right[:] = conv_R[size_impulse : 2 * size_impulse - 1]
        out_left[start_samp:end_samp] = out_L_block
        out_right[start_samp:end_samp] = out_R_block

    return np.column_stack([out_left[: len(in_data)], out_right[: len(in_data)]])


def convolve(
    in_path,
    filter_path,
    out_path,
    window_type="rectangle",
    brighten=False,
    normalize=True,
    knots=None,
    num_taps=2047,
):
    in_data, sr = read_audio(in_path)

    if knots is not None:
        out_data = _process_firfit(in_data, knots, num_taps, sr)
        if normalize:
            out_data = normalize_audio(out_data)
        write_audio(out_path, out_data, sr)
        return

    size_impulse, size_fft = 128, 256
    imp_left, imp_right = _prepare_filter_impulse(
        filter_path, window_type, size_impulse
    )

    fft_imp_L, fft_imp_R = (
        fft.rfft(imp_left, n=size_fft),
        fft.rfft(imp_right, n=size_fft),
    )
    if brighten:
        fft_imp_L, fft_imp_R = _apply_brighten(fft_imp_L), _apply_brighten(fft_imp_R)

    stereo_out = _process_convolution_blocks(
        in_data, fft_imp_L, fft_imp_R, size_impulse, size_fft
    )

    if normalize:
        stereo_out = normalize_audio(stereo_out)

    write_audio(out_path, stereo_out, sr)
