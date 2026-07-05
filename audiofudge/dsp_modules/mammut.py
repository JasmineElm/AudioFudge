"""DSP module for Mammut."""

import numpy as np
import scipy.fft as fft

from .io import read_audio, write_audio
from .mammut_utils import interpolate_angles
from .utils import normalize_audio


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
    # Read audio (samples, channels)
    data, sr = read_audio(in_path)
    num_samples, num_channels = data.shape

    # Power-of-two FFT window size calculation matching Mammut C++
    fft_size = 2 ** int(np.ceil(np.log2(num_samples)))
    if dobler > 0:
        dobler_val = min(max(int(dobler), 0), 4)
        fft_size *= 2**dobler_val

    ch_mags = []
    ch_phs = []

    for ch in range(num_channels):
        channel_data = data[:, ch]

        # Zero-pad to fft_size
        padded_data = np.zeros(fft_size, dtype=np.float32)
        padded_data[:num_samples] = channel_data

        # Perform rfft
        spectrum = fft.rfft(padded_data)
        mag = np.abs(spectrum)
        phs = np.angle(spectrum)

        N_bins = len(mag)

        # 1. Gain
        if gain_multiplier != 1.0:
            mag = mag * gain_multiplier

        # 2. Filter
        if filter_lower > 0.0 or filter_upper > 0.0:
            binfreq = sr / fft_size
            low = int(filter_lower / binfreq)
            up = int(filter_upper / binfreq)
            low = max(0, min(low, N_bins - 1))
            up = max(0, min(up, N_bins - 1))
            if low > up:
                low, up = up, low
            mid = (low + up) // 2

            sharp = filter_sharpness
            if sharp == 11.0:
                sharp_val = 0.0
            else:
                sharp_val = 1.0 / sharp if sharp != 0.0 else 0.0

            k_low = np.arange(low, mid + 1)
            factors_low = sharp_val ** (k_low - low + 1)
            mag[k_low] *= factors_low

            k_high = np.arange(mid + 1, up + 1)
            factors_high = sharp_val ** (up - k_high + 1)
            mag[k_high] *= factors_high

        # 3. Keep Peaks
        if keep_peaks:
            mag_prev = np.roll(mag, 1)
            mag_prev[0] = 0.0
            mag_next = np.roll(mag, -1)
            mag_next[-1] = 0.0
            peaks_mask = (mag >= mag_prev) & (mag >= mag_next)
            mag[~peaks_mask] = 0.0

        # 4. Thresholding matching Mammut's absolute scaling and remove_above flag
        if threshold_level > 0.0 or threshold_db > -120.0:
            scale_factor = fft_size / 350.0
            scaled_mag = mag * scale_factor
            if threshold_level > 0.0:
                thresh = threshold_level
            else:
                thresh = 10.0 ** (threshold_db / 20.0)

            if remove_above_threshold:
                mask = scaled_mag > thresh
            else:
                mask = scaled_mag < thresh
            mag[mask] = 0.0

        # 5. Derivative Amplitude
        if deriv_amp_mul != 0.0:
            mag_prev = np.roll(mag, 1)
            mag_prev[0] = 0.0
            da = (mag - mag_prev) * deriv_amp_mul
            neg_mask = da < 0
            mag = np.abs(da)
            phs[neg_mask] = phs[neg_mask] + np.pi

        # 6. Invert
        if invert_block_size > 0.0:
            block_len = int(invert_block_size * N_bins / 100.0)
            if block_len > 1:
                num_blocks = int(100.0 / invert_block_size)
                for b in range(num_blocks):
                    start = b * block_len
                    end = start + block_len
                    if start >= N_bins:
                        break
                    if end > N_bins:
                        end = N_bins
                    mag[start:end] = mag[start:end][::-1]
                    phs[start:end] = -phs[start:end][::-1]

        # 7. Mirroring (frequency-centered conjugate mirroring matching Mammut's mirror_ok)
        if mirror_freq > 0.0 or mirror:
            freq = mirror_freq if mirror_freq > 0.0 else 19254.9
            binfreq = sr / fft_size
            num = int(freq / binfreq)
            new_mag = np.zeros_like(mag)
            new_phs = np.zeros_like(phs)
            i_indices = np.arange(N_bins)
            j_indices = 2 * num - i_indices
            valid_mask = (j_indices >= 0) & (j_indices < N_bins)
            new_mag[valid_mask] = mag[j_indices[valid_mask]]
            new_phs[valid_mask] = -phs[j_indices[valid_mask]]
            mag = new_mag
            phs = new_phs

        # 7a. Wobble (Standalone forward-mapped spectral transform matching Mammut's wobble_ok)
        if wobble_amp > 0.0 and wobble_freq > 0.0:
            new_mag = np.zeros_like(mag)
            new_phs = np.zeros_like(phs)
            i_indices = np.arange(N_bins)
            tnum = (
                0.5
                * (np.sin(4.0 * np.pi * i_indices * wobble_freq / fft_size) + 1.0)
                * wobble_amp
                * fft_size
                / 4.0
                + i_indices
            ).astype(np.int32)
            valid_mask = (tnum >= 0) & (tnum < N_bins)
            new_mag[tnum[valid_mask]] = mag[valid_mask]
            new_phs[tnum[valid_mask]] = phs[valid_mask]
            mag = new_mag
            phs = new_phs

        # 8. Block Swap (Stochastic shuffling matching Mammut's block_swap_ok)
        swaps = blockswap_swaps if blockswap_swaps > 0 else swap_blocks
        if swaps > 0:
            size = blockswap_size if blockswap_size > 0.0 else 100.0
            length = int(size * N_bins / 100.0)
            if length > 2:
                for _ in range(swaps):
                    s = np.random.randint(0, N_bins)
                    cur_len = length
                    if s + cur_len >= N_bins:
                        cur_len = N_bins - s - 1
                    if cur_len <= 2:
                        continue
                    half_len = cur_len // 2
                    idx1 = slice(s, s + half_len)
                    idx2 = slice(s + half_len, s + 2 * half_len)
                    mag[idx1], mag[idx2] = mag[idx2].copy(), mag[idx1].copy()
                    phs[idx1], phs[idx2] = phs[idx2].copy(), phs[idx1].copy()

        # 9. Amplitude to Phase
        if amp_to_phase_mul != 0.0:
            phs += mag * (amp_to_phase_mul * 1000.0)

        ch_mags.append(mag)
        ch_phs.append(phs)

    out_mags = []
    out_phs = []

    for ch in range(num_channels):
        mag = ch_mags[ch]
        phs = ch_phs[ch]
        N_bins = len(mag)
        M = N_bins - 1

        j = np.arange(N_bins, dtype=np.float32)
        x = j / M

        if stretch_exponent > 0.0 and stretch_exponent != 1.0:
            x_mapped = x ** (1.0 / stretch_exponent)
        else:
            x_mapped = x

        if stretch_ratio > 0.0 and stretch_ratio != 1.0:
            x_mapped = x_mapped / stretch_ratio

        k = x_mapped * M
        if bin_shift != 0.0:
            k += bin_shift

        k = np.clip(k, 0, M)

        k_floor = np.floor(k).astype(np.int32)
        k_ceil = np.ceil(k).astype(np.int32)
        k_ceil = np.clip(k_ceil, 0, M)
        frac = k - k_floor

        new_mag = (1.0 - frac) * mag[k_floor] + frac * mag[k_ceil]
        new_phs = interpolate_angles(phs[k_floor], phs[k_ceil], frac)

        if phase_scale != 1.0:
            new_phs = new_phs * phase_scale

        if phase_shift != 0.0:
            new_phs = new_phs + phase_shift

        if phase_random > 0.0:
            rand_phases = np.random.uniform(-np.pi, np.pi, N_bins).astype(np.float32)
            new_phs = interpolate_angles(new_phs, rand_phases, phase_random)

        out_mags.append(new_mag)
        out_phs.append(new_phs)

    if num_channels == 2:
        if phase_swap:
            out_phs[0], out_phs[1] = out_phs[1].copy(), out_phs[0].copy()

        if crossover_prob > 0.0:
            N_bins = len(out_mags[0])
            toggles = np.random.uniform(0, 1, N_bins) < crossover_prob
            state = np.zeros(N_bins, dtype=bool)
            current = False
            for idx in range(N_bins):
                if toggles[idx]:
                    current = not current
                state[idx] = current

            swap_idx = np.where(state)[0]
            if len(swap_idx) > 0:
                temp_mag = out_mags[0][swap_idx].copy()
                out_mags[0][swap_idx] = out_mags[1][swap_idx]
                out_mags[1][swap_idx] = temp_mag

                temp_phs = out_phs[0][swap_idx].copy()
                out_phs[0][swap_idx] = out_phs[1][swap_idx]
                out_phs[1][swap_idx] = temp_phs

    out_channels = []
    for ch in range(num_channels):
        new_spectrum = out_mags[ch] * np.exp(out_phs[ch] * 1j)
        reconstructed = fft.irfft(new_spectrum)
        out_channels.append(reconstructed)

    out_samples = np.column_stack(out_channels)

    out_samples = normalize_audio(out_samples)

    write_audio(out_path, out_samples, sr)
