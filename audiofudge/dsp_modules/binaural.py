"""DSP module for Binaural."""

from contextlib import suppress
from pathlib import Path

import numpy as np
from scipy import fft

from . import hrtf_data
from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .sox_utils import _apply_earwax
from .utils import normalize_audio


def binaural(
    in_path,
    out_path,
    angle=0.0,
    elevation="EAR_LEVEL",
    trajectory_path=None,
    normalize=True,
    earwax=False,
):
    """
    Spatializes a mono sound file to stereo using Head-Related Transfer Functions.
    Supports optional earwax headphone crosstalk correction filter.
    """
    data, sr = read_audio(in_path)
    # Ensure input is mono (mixdown if stereo)
    if data.shape[1] > 1:
        data = np.mean(data, axis=1, keepdims=True)

    mono_data = data[:, 0]

    # Set elevation parameters
    elevation = elevation.upper()
    if elevation in ("ELEVATED", "E"):
        delays_table = hrtf_data.impulseDelayE
        prefix = "e"
    elif elevation in ("LOWERED", "L"):
        delays_table = hrtf_data.impulseDelayL
        prefix = "l"
    else:  # EAR_LEVEL
        delays_table = hrtf_data.impulseDelayZ
        prefix = "z"

    # Overlap-add convolution setup
    size_impulse = 128
    size_fft = 256

    # Trajectory parsing
    angles = []
    if trajectory_path and Path(trajectory_path).exists():
        with Path(trajectory_path).open() as f:
            for line in f:
                with suppress(ValueError):
                    angles.append(float(line.strip()))

    num_blocks = (len(mono_data) + size_impulse - 1) // size_impulse
    angle_env = parse_envelope(angle, num_blocks, default_val=0.0)

    # State overlap buffers
    overlap_left = np.zeros(size_impulse - 1, dtype=np.float32)
    overlap_right = np.zeros(size_impulse - 1, dtype=np.float32)

    out_left = np.zeros(len(mono_data) + size_impulse, dtype=np.float32)
    out_right = np.zeros(len(mono_data) + size_impulse, dtype=np.float32)

    # Helper to get impulse and delay for a specific angle
    def get_impulse_pair(deg):
        deg = deg % 360.0
        near_pos = 30 * int(deg // 30)
        ratio = (deg - near_pos) / 30.0

        idx_A = near_pos // 30
        idx_B = (idx_A + 1) % 12

        # Get variable names dynamically from hrtf_data module
        arrA_L_name = f"a{near_pos:03d}{prefix}"
        arrA_R_name = f"a{((360 - near_pos) % 360):03d}{prefix}"

        next_pos = (near_pos + 30) % 360
        arrB_L_name = f"a{next_pos:03d}{prefix}"
        arrB_R_name = f"a{((360 - next_pos) % 360):03d}{prefix}"

        arrA_L = getattr(hrtf_data, arrA_L_name)
        arrA_R = getattr(hrtf_data, arrA_R_name)
        arrB_L = getattr(hrtf_data, arrB_L_name)
        arrB_R = getattr(hrtf_data, arrB_R_name)

        delayA_L = delays_table[idx_A]
        delayA_R = delays_table[(12 - idx_A) % 12]
        delayB_L = delays_table[idx_B]
        delayB_R = delays_table[(12 - idx_B) % 12]

        # Mix/Copy Left
        if ratio == 0.0:
            imp_L = copy_hrtf_impulse(arrA_L, delayA_L)
            imp_R = copy_hrtf_impulse(arrA_R, delayA_R)
        else:
            imp_L = mix_hrtf_impulses(arrA_L, arrB_L, ratio, delayA_L, delayB_L)
            imp_R = mix_hrtf_impulses(arrA_R, arrB_R, ratio, delayA_R, delayB_R)

        return imp_L, imp_R

    def copy_hrtf_impulse(source, delay):
        target = np.zeros(size_impulse, dtype=np.float32)
        for m in range(min(128, len(source))):
            n = delay + m
            if n < size_impulse:
                target[n] = source[m]
        return target

    def mix_hrtf_impulses(sourceA, sourceB, percentB, delayA, delayB):
        target = np.zeros(size_impulse, dtype=np.float32)
        for m in range(min(128, len(sourceA))):
            n = delayA + m
            if n < size_impulse:
                target[n] += sourceA[m] * (1.0 - percentB)
        for m in range(min(128, len(sourceB))):
            n = delayB + m
            if n < size_impulse:
                target[n] += sourceB[m] * percentB
        return target

    # Process block by block
    for block_idx in range(num_blocks):
        start_samp = block_idx * size_impulse
        end_samp = start_samp + size_impulse
        block = mono_data[start_samp:end_samp]

        # Zero-pad block if short
        if len(block) < size_impulse:
            block = np.pad(block, (0, size_impulse - len(block)))

        # Determine angle for this block
        if angles:
            # Interpolate or lookup angle from trajectory
            # trajectory coordinates mapped across total blocks
            traj_idx = int(block_idx * len(angles) / num_blocks)
            traj_idx = min(traj_idx, len(angles) - 1)
            curr_angle = angles[traj_idx]
        else:
            curr_angle = angle_env[block_idx]

        imp_L, imp_R = get_impulse_pair(curr_angle)

        # Convolve using FFT (Overlap-add)
        block_fft = fft.rfft(block, n=size_fft)

        fft_imp_L = fft.rfft(imp_L, n=size_fft)
        fft_imp_R = fft.rfft(imp_R, n=size_fft)

        # Frequency domain multiplication
        conv_L_fft = block_fft * fft_imp_L
        conv_R_fft = block_fft * fft_imp_R

        # Back to time domain
        conv_L = fft.irfft(conv_L_fft, n=size_fft)
        conv_R = fft.irfft(conv_R_fft, n=size_fft)

        # Overlap-add
        out_L_block = conv_L[:size_impulse].copy()
        out_R_block = conv_R[:size_impulse].copy()

        out_L_block[: size_impulse - 1] += overlap_left
        out_R_block[: size_impulse - 1] += overlap_right

        overlap_left[:] = conv_L[size_impulse : 2 * size_impulse - 1]
        overlap_right[:] = conv_R[size_impulse : 2 * size_impulse - 1]

        out_left[start_samp:end_samp] = out_L_block
        out_right[start_samp:end_samp] = out_R_block

    stereo_out = np.column_stack(
        [out_left[: len(mono_data)], out_right[: len(mono_data)]]
    )

    if earwax:
        stereo_out = _apply_earwax(stereo_out)

    if normalize:
        stereo_out = normalize_audio(stereo_out)

    write_audio(out_path, stereo_out, sr)


# -----------------------------------------------------------------------------
# 3. Spectral Convolution
# -----------------------------------------------------------------------------
