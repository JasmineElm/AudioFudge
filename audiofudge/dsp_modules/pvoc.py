"""DSP module for Pvoc."""

import numpy as np
import scipy.fft as fft

from . import windows
from .envelopes import parse_envelope
from .io import read_audio, write_audio


def _prepare_pvoc_envelopes(
    stretch, shift, gate_thresh_db, data_len, window_size, decimation
):
    check_shift = parse_envelope(shift, 1, default_val=0.0)
    is_time_stretch = check_shift[0] == 0.0

    num_blocks = max(1, (data_len - window_size) // decimation + 1)
    stretch_env = parse_envelope(stretch, num_blocks, default_val=1.0)
    stretch_env = np.clip(stretch_env, 0.01, None)
    shift_env = parse_envelope(shift, num_blocks, default_val=0.0)
    gate_thresh_env = parse_envelope(gate_thresh_db, num_blocks, default_val=-100.0)

    if is_time_stretch:
        interpolation_env = np.clip([int(decimation * s) for s in stretch_env], 1, None)
    else:
        interpolation_env = np.full(num_blocks, decimation, dtype=np.int32)

    return (
        is_time_stretch,
        num_blocks,
        stretch_env,
        shift_env,
        gate_thresh_env,
        interpolation_env,
    )


def _get_pvoc_windows(window_type, window_size, interpolation_env):
    analysis_win = windows.get_window(window_type, window_size)
    synthesis_win = windows.get_window(window_type, window_size)

    sum_anal = np.sum(analysis_win)
    anal_factor = 2.0 / sum_anal if sum_anal != 0 else 1.0
    analysis_win *= anal_factor
    synthesis_win *= anal_factor

    sum_synth_sq = 0.0
    initial_interpolation = int(interpolation_env[0])
    for i in range(0, window_size, initial_interpolation):
        sum_synth_sq += synthesis_win[i] ** 2
    if sum_synth_sq != 0:
        synthesis_win *= 1.0 / sum_synth_sq

    return analysis_win, synthesis_win


def _compute_phase_diff(
    phase, last_phase_in, magnitude, phase_locking, phase_per_band, half_points
):
    if not phase_locking:
        diff = phase - last_phase_in
        phase_diff = (diff + np.pi) % (2.0 * np.pi) - np.pi
        phase_diff[magnitude == 0.0] = 0.0
        return phase_diff

    phase_diff = np.zeros_like(phase)
    for k in range(half_points + 1):
        if magnitude[k] == 0.0:
            continue
        max_neighbor, best_diff = 0.0, 0.0

        if k > 0:
            max_neighbor = magnitude[k - 1]
            diff = (phase[k - 1] - last_phase_in[k - 1]) - phase_per_band
            best_diff = (diff + np.pi) % (2.0 * np.pi) - np.pi

        if magnitude[k] > max_neighbor:
            max_neighbor = magnitude[k]
            diff = phase[k] - last_phase_in[k]
            best_diff = (diff + np.pi) % (2.0 * np.pi) - np.pi

        if k < half_points and magnitude[k + 1] > max_neighbor:
            diff = (phase[k + 1] - last_phase_in[k + 1]) + phase_per_band
            best_diff = (diff + np.pi) % (2.0 * np.pi) - np.pi

        phase_diff[k] = best_diff
    return phase_diff


def _process_time_stretch_frame(
    magnitude,
    phase,
    last_phase_in,
    last_phase_out,
    scale_factor,
    phase_locking,
    decimation,
    fft_size,
    half_points,
):
    phase_per_band = (decimation * 2.0 * np.pi) / fft_size
    phase_diff = _compute_phase_diff(
        phase, last_phase_in, magnitude, phase_locking, phase_per_band, half_points
    )

    last_phase_in[:] = phase
    new_phase = (last_phase_out + phase_diff * scale_factor + np.pi) % (
        2.0 * np.pi
    ) - np.pi
    last_phase_out[:] = new_phase

    synth_spectrum = magnitude * np.exp(1j * new_phase)
    return fft.irfft(synth_spectrum, n=fft_size)


def _process_pitch_shift_frame(
    magnitude,
    phase,
    last_phase_in,
    last_amp,
    last_freq,
    phase_accumulator,
    cycles_frame,
    decimation,
    interpolation,
    fft_size,
    half_points,
    n_vec,
    n_quad,
):
    phase_diff = (phase - last_phase_in + np.pi) % (2.0 * np.pi) - np.pi
    last_phase_in[:] = phase

    inst_freq = phase_diff + np.arange(half_points + 1) * (
        2.0 * np.pi * decimation / fft_size
    )
    target_freq = inst_freq * cycles_frame / decimation

    amp_increment = (magnitude - last_amp) / interpolation
    freq_increment = (target_freq - last_freq) / interpolation

    phase_grid = (
        phase_accumulator[np.newaxis, :]
        + n_vec * last_freq[np.newaxis, :]
        + n_quad * freq_increment[np.newaxis, :]
    )
    amp_grid = last_amp[np.newaxis, :] + n_vec * amp_increment[np.newaxis, :]

    frame_out = np.sum(amp_grid * np.cos(phase_grid), axis=1)

    last_amp[:] = magnitude
    last_freq[:] = target_freq
    phase_accumulator[:] = (
        phase_accumulator
        + interpolation * last_freq
        + (interpolation * (interpolation - 1) / 2.0) * freq_increment
    )

    return frame_out


def _process_pvoc_channel(
    chan_data,
    analysis_win,
    synthesis_win,
    is_time_stretch,
    num_blocks,
    stretch_env,
    shift_env,
    gate_thresh_env,
    interpolation_env,
    gate_ratio,
    phase_locking,
    decimation,
    fft_size,
    window_size,
    half_points,
):
    last_phase_in = np.zeros(half_points + 1, dtype=np.float32)
    last_phase_out = np.zeros(half_points + 1, dtype=np.float32)
    last_amp = np.zeros(half_points + 1, dtype=np.float32)
    last_freq = np.zeros(half_points + 1, dtype=np.float32)
    phase_accumulator = np.zeros(half_points + 1, dtype=np.float32)

    n_vec, n_quad = None, None
    if not is_time_stretch:
        n_vec = np.arange(decimation, dtype=np.float32)[:, np.newaxis]
        n_quad = (n_vec * (n_vec - 1.0)) / 2.0

    out_buffer = np.zeros(
        int(np.sum(interpolation_env) + fft_size * 2), dtype=np.float32
    )
    in_ptr, out_ptr, block_idx = 0, 0, 0

    while in_ptr + window_size <= len(chan_data) and block_idx < num_blocks:
        min_amp = 10.0 ** (gate_thresh_env[block_idx] / 20.0)
        interpolation = int(interpolation_env[block_idx])

        cycles_frame, scale_factor = 0.0, 1.0
        if not is_time_stretch:
            cycles_frame = (2.0 ** (shift_env[block_idx] / 12.0)) / decimation
        else:
            scale_factor = stretch_env[block_idx]

        windowed = chan_data[in_ptr : in_ptr + window_size] * analysis_win
        folded = np.roll(windowed, in_ptr % fft_size)
        spectrum = fft.rfft(folded)
        magnitude, phase = np.abs(spectrum), np.angle(spectrum)

        gate_mask = (magnitude >= gate_ratio * np.max(magnitude)) & (
            magnitude >= min_amp
        )
        magnitude[~gate_mask] = 0.0

        if is_time_stretch:
            synth_folded = _process_time_stretch_frame(
                magnitude,
                phase,
                last_phase_in,
                last_phase_out,
                scale_factor,
                phase_locking,
                decimation,
                fft_size,
                half_points,
            )
            unrolled = np.roll(synth_folded, -(out_ptr % fft_size))
            out_buffer[out_ptr : out_ptr + window_size] += unrolled * synthesis_win
        else:
            frame_out = _process_pitch_shift_frame(
                magnitude,
                phase,
                last_phase_in,
                last_amp,
                last_freq,
                phase_accumulator,
                cycles_frame,
                decimation,
                interpolation,
                fft_size,
                half_points,
                n_vec,
                n_quad,
            )
            out_buffer[out_ptr : out_ptr + interpolation] += frame_out

        in_ptr += decimation
        out_ptr += interpolation
        block_idx += 1

    return out_buffer[:out_ptr]


def phase_vocoder(
    in_path,
    out_path,
    stretch=1.0,
    shift=0.0,
    window_type="hamming",
    fft_size=1024,
    overlap=4,
    phase_locking=False,
    gate_thresh_db=-100.0,
    gate_ratio=0.0,
):
    if fft_size < 2 or overlap <= 0 or overlap > fft_size:
        raise ValueError("Invalid fft_size or overlap")

    data, sr = read_audio(in_path)
    window_size = fft_size
    decimation, half_points = window_size // overlap, fft_size // 2

    (
        is_time_stretch,
        num_blocks,
        stretch_env,
        shift_env,
        gate_thresh_env,
        interpolation_env,
    ) = _prepare_pvoc_envelopes(
        stretch, shift, gate_thresh_db, len(data), window_size, decimation
    )

    analysis_win, synthesis_win = _get_pvoc_windows(
        window_type, window_size, interpolation_env
    )

    out_samples = []
    for chan in range(data.shape[1]):
        out_samples.append(
            _process_pvoc_channel(
                data[:, chan],
                analysis_win,
                synthesis_win,
                is_time_stretch,
                num_blocks,
                stretch_env,
                shift_env,
                gate_thresh_env,
                interpolation_env,
                gate_ratio,
                phase_locking,
                decimation,
                fft_size,
                window_size,
                half_points,
            )
        )

    write_audio(out_path, np.column_stack(out_samples), sr)
