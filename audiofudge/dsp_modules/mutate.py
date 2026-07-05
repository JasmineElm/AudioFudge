"""DSP module for Mutate."""

import numpy as np
import scipy.fft as fft

from . import windows
from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .utils import normalize_audio


def _pick_mutate_table(om, persist, small_dec, num_steps, half_points):
    # Turn off some randomly based on persistence
    for idx in range(num_steps):
        if persist < np.random.rand():
            small_dec[idx] = False

    old_count = np.sum(small_dec)
    target_count = int(om * num_steps)

    if old_count < target_count:
        choices = np.where(~small_dec)[0]
        if len(choices) > 0:
            turn_on = np.random.choice(
                choices,
                size=min(len(choices), target_count - old_count),
                replace=False,
            )
            small_dec[turn_on] = True
    elif old_count > target_count:
        choices = np.where(small_dec)[0]
        if len(choices) > 0:
            turn_off = np.random.choice(
                choices,
                size=min(len(choices), old_count - target_count),
                replace=False,
            )
            small_dec[turn_off] = False

    decision = np.zeros(half_points + 1, dtype=bool)
    next_octave = -1.0 / 3.0
    next_div = int((2.0**next_octave) * half_points)

    step_idx = num_steps - 1
    for band in range(half_points, -1, -1):
        if band <= next_div:
            step_idx = max(0, step_idx - 1)
            next_octave -= 1.0 / 3.0
            next_div = int((2.0**next_octave) * half_points)
        decision[band] = small_dec[step_idx]

    return decision


def _mutate_operator(op_type, s_delta, t_delta, om):
    if op_type == "ISIM":
        return t_delta
    elif op_type == "IUIM":
        return -np.abs(t_delta) if s_delta < 0.0 else np.abs(t_delta)
    elif op_type == "LCM":
        return -np.abs(s_delta) if t_delta < 0.0 else np.abs(s_delta)
    elif op_type == "USIM":
        return s_delta + om * (t_delta - s_delta)
    elif op_type == "UUIM":
        val = s_delta + om * (t_delta - s_delta)
        return -np.abs(val) if s_delta < 0.0 else np.abs(val)
    return s_delta


def _get_deltas(
    k,
    absolute,
    src_amp,
    tgt_amp,
    sav,
    tav,
    omega,
    src_prev_spectrum,
    tgt_prev_spectrum,
    mut_prev_spectrum,
    src_phase,
    tgt_phase,
):
    if absolute:
        src_amp_delta = src_amp[k] - sav
        tgt_amp_delta = tgt_amp[k] - tav
        mut_amp_j = (1.0 - omega) * sav + omega * tav
    else:
        src_amp_delta = src_amp[k] - np.abs(src_prev_spectrum[k])
        tgt_amp_delta = tgt_amp[k] - np.abs(tgt_prev_spectrum[k])
        mut_amp_j = np.abs(mut_prev_spectrum[k])

    src_phase_delta = (src_phase[k] - np.angle(src_prev_spectrum[k]) + np.pi) % (
        2.0 * np.pi
    ) - np.pi
    tgt_phase_delta = (tgt_phase[k] - np.angle(tgt_prev_spectrum[k]) + np.pi) % (
        2.0 * np.pi
    ) - np.pi

    return src_amp_delta, tgt_amp_delta, mut_amp_j, src_phase_delta, tgt_phase_delta


def _apply_mutation(
    k,
    m_type,
    dec_A,
    dec_B,
    src_amp_delta,
    tgt_amp_delta,
    src_phase_delta,
    tgt_phase_delta,
    omega,
):
    if m_type in ("ISIM", "IUIM", "LCM", "USIM", "UUIM"):
        if m_type in ("ISIM", "IUIM", "LCM"):
            if dec_A[k]:
                mut_amp_delta = _mutate_operator(
                    m_type, src_amp_delta, tgt_amp_delta, omega
                )
                mut_phase_delta = _mutate_operator(
                    m_type, src_phase_delta, tgt_phase_delta, omega
                )
            else:
                mut_amp_delta, mut_phase_delta = src_amp_delta, src_phase_delta
        else:
            mut_amp_delta = _mutate_operator(
                m_type, src_amp_delta, tgt_amp_delta, omega
            )
            mut_phase_delta = _mutate_operator(
                m_type, src_phase_delta, tgt_phase_delta, omega
            )
    elif m_type == "LCMIUIM":
        if dec_A[k]:
            mut_amp_delta = _mutate_operator("LCM", src_amp_delta, tgt_amp_delta, omega)
            mut_phase_delta = _mutate_operator(
                "LCM", src_phase_delta, tgt_phase_delta, omega
            )
        else:
            mut_amp_delta, mut_phase_delta = src_amp_delta, src_phase_delta
        if dec_B[k]:
            mut_amp_delta = _mutate_operator(
                "IUIM", mut_amp_delta, tgt_amp_delta, omega
            )
            mut_phase_delta = _mutate_operator(
                "IUIM", mut_phase_delta, tgt_phase_delta, omega
            )
    elif m_type == "LCMUUIM":
        if dec_A[k]:
            mut_amp_delta = _mutate_operator("LCM", src_amp_delta, tgt_amp_delta, omega)
            mut_phase_delta = _mutate_operator(
                "LCM", src_phase_delta, tgt_phase_delta, omega
            )
        else:
            mut_amp_delta, mut_phase_delta = src_amp_delta, src_phase_delta
        mut_amp_delta = _mutate_operator("UUIM", mut_amp_delta, tgt_amp_delta, omega)
        mut_phase_delta = _mutate_operator(
            "UUIM", mut_phase_delta, tgt_phase_delta, omega
        )
    else:
        mut_amp_delta, mut_phase_delta = src_amp_delta, src_phase_delta
    return mut_amp_delta, mut_phase_delta


def _compute_frame_spectrum(frame, win, window_size, fft_size, curr_time):
    folded = np.zeros(fft_size, dtype=np.float32)
    frame_win = frame * win
    for idx in range(window_size):
        folded[curr_time] += frame_win[idx]
        curr_time = (curr_time + 1) % fft_size
    spec = fft.rfft(folded)
    return np.abs(spec), np.angle(spec)


def _process_channel(
    src_chan,
    tgt_chan,
    min_len,
    m_type,
    omega_env,
    persistence,
    emphasis,
    absolute,
    sav,
    tav,
    win,
    fft_size,
    decimation,
    half_points,
    num_steps,
):
    window_size = len(win)
    src_prev = np.zeros(half_points + 1, dtype=np.complex64)
    tgt_prev = np.zeros(half_points + 1, dtype=np.complex64)
    mut_prev = np.zeros(half_points + 1, dtype=np.complex64)
    out_buf = np.zeros(min_len * 2 + fft_size, dtype=np.float32)
    in_ptr, out_ptr, block_idx = 0, 0, 0

    small_dec_A = np.zeros(num_steps, dtype=bool)
    small_dec_B = np.zeros(num_steps, dtype=bool)

    while in_ptr + window_size <= min_len:
        omega = omega_env[block_idx]
        src_frame = src_chan[in_ptr : in_ptr + window_size]
        tgt_frame = tgt_chan[in_ptr : in_ptr + window_size]

        src_amp, src_phase = _compute_frame_spectrum(
            src_frame, win, window_size, fft_size, in_ptr % fft_size
        )
        tgt_amp, tgt_phase = _compute_frame_spectrum(
            tgt_frame, win, window_size, fft_size, in_ptr % fft_size
        )

        dec_A = _pick_mutate_table(
            omega, persistence, small_dec_A, num_steps, half_points
        )
        dec_B = _pick_mutate_table(
            omega, persistence, small_dec_B, num_steps, half_points
        )

        mut_amp = np.zeros(half_points + 1, dtype=np.float32)
        mut_phase = np.zeros(half_points + 1, dtype=np.float32)

        for k in range(half_points + 1):
            src_amp_d, tgt_amp_d, mut_amp_j, src_phase_d, tgt_phase_d = _get_deltas(
                k,
                absolute,
                src_amp,
                tgt_amp,
                sav,
                tav,
                omega,
                src_prev,
                tgt_prev,
                mut_prev,
                src_phase,
                tgt_phase,
            )

            mut_amp_d, mut_phase_d = _apply_mutation(
                k,
                m_type,
                dec_A,
                dec_B,
                src_amp_d,
                tgt_amp_d,
                src_phase_d,
                tgt_phase_d,
                omega,
            )

            mut_amp_res = (
                mut_amp_j + (1.0 - emphasis) * mut_amp_d
                if emphasis >= 0.0
                else (1.0 + emphasis) * mut_amp_j + mut_amp_d
            )
            mut_amp[k] = max(0.0, mut_amp_res)
            mut_phase[k] = (np.angle(mut_prev[k]) + mut_phase_d + np.pi) % (
                2.0 * np.pi
            ) - np.pi

            src_prev[k] = src_amp[k] * np.exp(1j * src_phase[k])
            tgt_prev[k] = tgt_amp[k] * np.exp(1j * tgt_phase[k])
            mut_prev[k] = mut_amp[k] * np.exp(1j * mut_phase[k])

        synth_folded = fft.irfft(mut_amp * np.exp(1j * mut_phase), n=fft_size)
        curr_out_time = out_ptr % fft_size
        for idx in range(window_size):
            out_buf[out_ptr + idx] += synth_folded[curr_out_time] * win[idx]
            curr_out_time = (curr_out_time + 1) % fft_size

        in_ptr += decimation
        out_ptr += decimation
        block_idx += 1

    return out_buf[:out_ptr]


def mutate(
    source_path,
    target_path,
    out_path,
    mutation_type="USIM",
    omega=0.5,
    persistence=0.9,
    emphasis=0.0,
    absolute=False,
    sav_db=-40.0,
    tav_db=-40.0,
):
    src_data, sr = read_audio(source_path)
    tgt_data, _ = read_audio(target_path)

    fft_size, overlap = 1024, 4
    decimation, half_points = fft_size // overlap, fft_size // 2

    win = windows.get_window("hamming", fft_size)
    win *= 2.0 / np.sum(win) if np.sum(win) != 0 else 1.0

    sav, tav = 10.0 ** (sav_db / 20.0), 10.0 ** (tav_db / 20.0)
    m_type = mutation_type.upper()
    num_steps = int(np.log2(half_points) * 3)

    num_chans = max(src_data.shape[1], tgt_data.shape[1])
    min_len = min(len(src_data), len(tgt_data))
    num_blocks = (min_len - fft_size) // decimation + 1
    omega_env = parse_envelope(omega, num_blocks, default_val=0.5)

    out_chans = []
    for chan in range(num_chans):
        src_chan = src_data[:min_len, chan if chan < src_data.shape[1] else 0]
        tgt_chan = tgt_data[:min_len, chan if chan < tgt_data.shape[1] else 0]
        out_chans.append(
            _process_channel(
                src_chan,
                tgt_chan,
                min_len,
                m_type,
                omega_env,
                persistence,
                emphasis,
                absolute,
                sav,
                tav,
                win,
                fft_size,
                decimation,
                half_points,
                num_steps,
            )
        )

    out_samples = np.column_stack(out_chans)
    out_samples = normalize_audio(out_samples)

    write_audio(out_path, out_samples, sr)
