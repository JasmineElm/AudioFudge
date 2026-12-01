"""DSP module for Mammut."""

from __future__ import annotations

import numpy as np
from scipy import fft

from .io import read_audio, write_audio
from .mammut_utils import interpolate_angles
from .utils import normalize_audio


def _apply_mammut_filter(
    mag: np.ndarray,
    sr: int,
    fft_size: int,
    filter_lower: float,
    filter_upper: float,
    filter_sharpness: float,
) -> None:
    """Apply Mammut's in-place band attenuation filter."""
    if filter_lower <= 0.0 and filter_upper <= 0.0:
        return
    n_bins = len(mag)
    binfreq = sr / fft_size
    low = max(0, min(int(filter_lower / binfreq), n_bins - 1))
    up = max(0, min(int(filter_upper / binfreq), n_bins - 1))
    if low > up:
        low, up = up, low
    mid = (low + up) // 2

    if filter_sharpness in (0.0, 11.0):
        sharp_val = 0.0
    else:
        sharp_val = 1.0 / filter_sharpness

    k_low = np.arange(low, mid + 1)
    mag[k_low] *= sharp_val ** (k_low - low + 1)
    k_high = np.arange(mid + 1, up + 1)
    mag[k_high] *= sharp_val ** (up - k_high + 1)


def _apply_mammut_peaks_and_threshold(
    mag: np.ndarray,
    fft_size: int,
    keep_peaks: bool,
    threshold_db: float,
    threshold_level: float,
    remove_above_threshold: bool,
) -> None:
    """Apply optional peak isolation and magnitude thresholding in-place."""
    if keep_peaks:
        mag_prev = np.roll(mag, 1)
        mag_prev[0] = 0.0
        mag_next = np.roll(mag, -1)
        mag_next[-1] = 0.0
        peaks_mask = (mag >= mag_prev) & (mag >= mag_next)
        mag[~peaks_mask] = 0.0

    if threshold_level > 0.0 or threshold_db > -120.0:
        scaled_mag = mag * (fft_size / 350.0)
        thresh = (
            threshold_level if threshold_level > 0.0 else 10.0 ** (threshold_db / 20.0)
        )
        mask = scaled_mag > thresh if remove_above_threshold else scaled_mag < thresh
        mag[mask] = 0.0


def _apply_mammut_invert_and_mirror(
    mag: np.ndarray,
    phs: np.ndarray,
    sr: int,
    fft_size: int,
    invert_block_size: float,
    mirror: bool,
    mirror_freq: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply block inversion and conjugate frequency mirroring."""
    n_bins = len(mag)
    if invert_block_size > 0.0:
        block_len = int(invert_block_size * n_bins / 100.0)
        if block_len > 1:
            num_blocks = int(100.0 / invert_block_size)
            for block_idx in range(num_blocks):
                start = block_idx * block_len
                if start >= n_bins:
                    break
                end = min(start + block_len, n_bins)
                mag[start:end] = mag[start:end][::-1]
                phs[start:end] = -phs[start:end][::-1]

    if mirror_freq > 0.0 or mirror:
        freq = mirror_freq if mirror_freq > 0.0 else 19254.9
        num = int(freq / (sr / fft_size))
        new_mag = np.zeros_like(mag)
        new_phs = np.zeros_like(phs)
        j_indices = 2 * num - np.arange(n_bins)
        valid_mask = (j_indices >= 0) & (j_indices < n_bins)
        new_mag[valid_mask] = mag[j_indices[valid_mask]]
        new_phs[valid_mask] = -phs[j_indices[valid_mask]]
        mag, phs = new_mag, new_phs

    return mag, phs


def _apply_mammut_wobble_and_blockswap(
    mag: np.ndarray,
    phs: np.ndarray,
    fft_size: int,
    wobble_freq: float,
    wobble_amp: float,
    swaps: int,
    blockswap_size: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply spectral wobble and stochastic block swapping."""
    n_bins = len(mag)
    if wobble_amp > 0.0 and wobble_freq > 0.0:
        new_mag = np.zeros_like(mag)
        new_phs = np.zeros_like(phs)
        i_indices = np.arange(n_bins)
        tnum = (
            0.5
            * (np.sin(4.0 * np.pi * i_indices * wobble_freq / fft_size) + 1.0)
            * wobble_amp
            * fft_size
            / 4.0
            + i_indices
        ).astype(np.int32)
        valid_mask = (tnum >= 0) & (tnum < n_bins)
        new_mag[tnum[valid_mask]] = mag[valid_mask]
        new_phs[tnum[valid_mask]] = phs[valid_mask]
        mag, phs = new_mag, new_phs

    if swaps > 0:
        size = blockswap_size if blockswap_size > 0.0 else 100.0
        length = int(size * n_bins / 100.0)
        if length > 2:
            for _ in range(swaps):
                start = np.random.randint(0, n_bins)
                cur_len = min(length, n_bins - start - 1)
                if cur_len <= 2:
                    continue
                half_len = cur_len // 2
                idx1 = slice(start, start + half_len)
                idx2 = slice(start + half_len, start + 2 * half_len)
                mag[idx1], mag[idx2] = mag[idx2].copy(), mag[idx1].copy()
                phs[idx1], phs[idx2] = phs[idx2].copy(), phs[idx1].copy()

    return mag, phs


def _apply_mammut_stretch_and_phase(
    mag: np.ndarray,
    phs: np.ndarray,
    stretch_ratio: float,
    stretch_exponent: float,
    bin_shift: float,
    phase_scale: float,
    phase_shift: float,
    phase_random: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply nonlinear spectral stretching, bin shifting, and phase modulation."""
    n_bins = len(mag)
    max_bin = n_bins - 1
    x_mapped = np.arange(n_bins, dtype=np.float32) / max_bin

    if stretch_exponent > 0.0 and stretch_exponent != 1.0:
        x_mapped = x_mapped ** (1.0 / stretch_exponent)
    if stretch_ratio > 0.0 and stretch_ratio != 1.0:
        x_mapped = x_mapped / stretch_ratio

    k = x_mapped * max_bin
    if bin_shift != 0.0:
        k += bin_shift
    k = np.clip(k, 0, max_bin)

    k_floor = np.floor(k).astype(np.int32)
    k_ceil = np.clip(np.ceil(k).astype(np.int32), 0, max_bin)
    frac = k - k_floor

    new_mag = (1.0 - frac) * mag[k_floor] + frac * mag[k_ceil]
    new_phs = interpolate_angles(phs[k_floor], phs[k_ceil], frac)
    if phase_scale != 1.0:
        new_phs = new_phs * phase_scale
    if phase_shift != 0.0:
        new_phs = new_phs + phase_shift
    if phase_random > 0.0:
        rand_phases = np.random.uniform(-np.pi, np.pi, n_bins).astype(np.float32)
        new_phs = interpolate_angles(new_phs, rand_phases, phase_random)

    return new_mag, new_phs


def _apply_stereo_effects(
    out_mags: list[np.ndarray],
    out_phs: list[np.ndarray],
    phase_swap: bool,
    crossover_prob: float,
) -> None:
    """Apply stereo phase swap and stochastic bin crossover in-place."""
    if phase_swap:
        out_phs[0], out_phs[1] = out_phs[1].copy(), out_phs[0].copy()

    if crossover_prob <= 0.0:
        return
    n_bins = len(out_mags[0])
    toggles = np.random.uniform(0, 1, n_bins) < crossover_prob
    state = np.cumsum(toggles) % 2 == 1
    swap_idx = np.where(state)[0]
    if len(swap_idx) > 0:
        temp_mag = out_mags[0][swap_idx].copy()
        out_mags[0][swap_idx] = out_mags[1][swap_idx]
        out_mags[1][swap_idx] = temp_mag

        temp_phs = out_phs[0][swap_idx].copy()
        out_phs[0][swap_idx] = out_phs[1][swap_idx]
        out_phs[1][swap_idx] = temp_phs


def mammut(
    in_path,
    out_path,
    stretch_ratio=1.0,
    stretch_exponent=1.0,
    wobble_freq=0.0,
    wobble_amp=0.0,
    bin_shift=0.0,
    phase_scale=1.0,
    phase_shift=0.0,
    phase_random=0.0,
    mirror=False,
    mirror_freq=0.0,
    swap_blocks=0,
    blockswap_swaps=0,
    blockswap_size=0.0,
    threshold_db=-120.0,
    threshold_level=0.0,
    remove_above_threshold=False,
    amp_to_phase_mul=0.0,
    deriv_amp_mul=0.0,
    filter_lower=0.0,
    filter_upper=0.0,
    filter_sharpness=10.0,
    invert_block_size=0.0,
    keep_peaks=False,
    crossover_prob=0.0,
    phase_swap=False,
    gain_multiplier=1.0,
    dobler=0,
):
    """
    HyperMammut global FFT spectral transformation algorithm.
    Performs a single gigantic FFT of the entire sound, applies spectral operations, and resynthesizes.
    """
    data, sr = read_audio(in_path)
    num_samples, num_channels = data.shape

    fft_size = 2 ** int(np.ceil(np.log2(num_samples)))
    if dobler > 0:
        fft_size *= 2 ** min(max(int(dobler), 0), 4)

    out_mags: list[np.ndarray] = []
    out_phs: list[np.ndarray] = []
    swaps = blockswap_swaps if blockswap_swaps > 0 else swap_blocks

    for ch in range(num_channels):
        padded_data = np.zeros(fft_size, dtype=np.float32)
        padded_data[:num_samples] = data[:, ch]
        spectrum = fft.rfft(padded_data)
        mag = np.abs(spectrum) * gain_multiplier
        phs = np.angle(spectrum)

        _apply_mammut_filter(
            mag, sr, fft_size, filter_lower, filter_upper, filter_sharpness
        )
        _apply_mammut_peaks_and_threshold(
            mag,
            fft_size,
            keep_peaks,
            threshold_db,
            threshold_level,
            remove_above_threshold,
        )
        if deriv_amp_mul != 0.0:
            mag_prev = np.roll(mag, 1)
            mag_prev[0] = 0.0
            da = (mag - mag_prev) * deriv_amp_mul
            mag = np.abs(da)
            phs[da < 0] += np.pi

        mag, phs = _apply_mammut_invert_and_mirror(
            mag, phs, sr, fft_size, invert_block_size, mirror, mirror_freq
        )
        mag, phs = _apply_mammut_wobble_and_blockswap(
            mag, phs, fft_size, wobble_freq, wobble_amp, swaps, blockswap_size
        )
        if amp_to_phase_mul != 0.0:
            phs += mag * (amp_to_phase_mul * 1000.0)

        new_mag, new_phs = _apply_mammut_stretch_and_phase(
            mag,
            phs,
            stretch_ratio,
            stretch_exponent,
            bin_shift,
            phase_scale,
            phase_shift,
            phase_random,
        )
        out_mags.append(new_mag)
        out_phs.append(new_phs)

    if num_channels == 2:
        _apply_stereo_effects(out_mags, out_phs, phase_swap, crossover_prob)

    out_channels = [
        fft.irfft(out_mags[ch] * np.exp(out_phs[ch] * 1j)) for ch in range(num_channels)
    ]
    write_audio(out_path, normalize_audio(np.column_stack(out_channels)), sr)
