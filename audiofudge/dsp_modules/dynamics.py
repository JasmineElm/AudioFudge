"""DSP module for Dynamics."""

from pathlib import Path

import numpy as np
from scipy import fft

from . import windows
from .io import read_audio, write_audio
from .utils import normalize_audio


def _prepare_dynamics_window(window_size):
    win = windows.get_window("hamming", window_size)
    sum_win = np.sum(win)
    win *= 2.0 / sum_win if sum_win != 0 else 1.0
    return win


def _get_trigger_reference(
    trig_chan, win, window_size, fft_size, decimation, half_points, threshold
):
    trig_ref = np.zeros(half_points + 1, dtype=np.float32)
    if trig_chan is None:
        return trig_ref

    t_ptr, count = 0, 0
    while t_ptr + window_size <= len(trig_chan) and count < 5:
        t_frame = trig_chan[t_ptr : t_ptr + window_size] * win
        t_folded = np.zeros(fft_size, dtype=np.float32)
        curr_t = t_ptr % fft_size
        for idx in range(window_size):
            t_folded[curr_t] += t_frame[idx]
            curr_t = (curr_t + 1) % fft_size
        trig_ref += np.abs(fft.rfft(t_folded))
        t_ptr += decimation
        count += 1

    if count > 0:
        trig_ref /= count
        trig_ref *= threshold
    return trig_ref


def _update_factors(
    cur_fac,
    magnitude,
    trig_ref,
    avg_frames,
    relative_thresh,
    threshold,
    dyn_type,
    factor,
    low_band,
    high_band,
    average,
    relative,
    trig_chan_present,
    increment,
    frame_idx,
):
    for k in range(len(cur_fac)):
        if k < low_band or k > high_band:
            continue

        if relative:
            trig_val = relative_thresh
        elif trig_chan_present:
            trig_val = trig_ref[k]
        else:
            trig_val = threshold

        if average:
            avg_frames[frame_idx, k] = magnitude[k]
            avg_val = np.mean(avg_frames[:, k])

            if dyn_type.lower() == "gate":
                ave_fac = (
                    avg_val / (avg_val + trig_val) if (avg_val + trig_val) > 0 else 0.0
                )
                cur_fac[k] = factor + (1.0 - factor) * ave_fac
            else:
                ave_fac = (
                    avg_val / (avg_val + trig_val) if (avg_val + trig_val) > 0 else 0.0
                )
                if factor > 1.0:
                    inv_fac = 1.0 / factor
                    cur_fac[k] = inv_fac + (1.0 - inv_fac) * ave_fac
                    cur_fac[k] = 1.0 / cur_fac[k] if cur_fac[k] > 0 else 1.0
                else:
                    cur_fac[k] = factor + (1.0 - factor) * ave_fac
        else:
            triggered = magnitude[k] < trig_val
            if triggered:
                cur_fac[k] += increment
                cur_fac[k] = (
                    max(factor, min(cur_fac[k], 1.0))
                    if factor <= 1.0
                    else min(factor, max(cur_fac[k], 1.0))
                )
            else:
                cur_fac[k] -= increment
                cur_fac[k] = (
                    min(1.0, max(cur_fac[k], factor))
                    if factor <= 1.0
                    else max(1.0, min(cur_fac[k], factor))
                )
    return cur_fac


def _apply_third_octave_grouping(cur_fac, half_points):
    last_div = half_points
    next_oct = -0.3333333333333
    next_div = int((2.0**next_oct) * half_points)
    num_bands = 0
    avg_fac = 0.0

    for k in range(half_points, -1, -1):
        if k <= next_div:
            if num_bands > 0:
                avg_fac /= num_bands
                cur_fac[next_div + 1 : last_div + 1] = avg_fac
            last_div = next_div
            next_oct -= 0.3333333333333
            next_div = int((2.0**next_oct) * half_points)
            num_bands = 0
            avg_fac = 0.0

        avg_fac += cur_fac[k]
        num_bands += 1


def _apply_gain_modifications(
    magnitude,
    cur_fac,
    trig_ref,
    relative_thresh,
    threshold,
    dyn_type,
    low_band,
    high_band,
    relative,
    trig_chan_present,
):
    for k in range(len(magnitude)):
        if k < low_band or k > high_band:
            continue

        if dyn_type.lower() == "gate":
            magnitude[k] *= cur_fac[k]
        else:
            trig_val = (
                relative_thresh
                if relative
                else (trig_ref[k] if trig_chan_present else threshold)
            )
            if trig_val > 0:
                tmp_amp = magnitude[k] / trig_val
                tmp_amp = (tmp_amp ** cur_fac[k]) * trig_val
                magnitude[k] = tmp_amp


def _process_dynamics_channel(
    chan_data,
    trig_chan,
    win,
    fft_size,
    decimation,
    half_points,
    threshold,
    dyn_type,
    factor,
    low_band,
    high_band,
    average,
    group,
    relative,
):
    window_size = len(win)
    cur_fac = np.ones(half_points + 1, dtype=np.float32)
    avg_frames = np.zeros((4, half_points + 1), dtype=np.float32)
    out_buf = np.zeros(len(chan_data) * 2 + fft_size, dtype=np.float32)

    trig_ref = _get_trigger_reference(
        trig_chan, win, window_size, fft_size, decimation, half_points, threshold
    )
    trig_chan_present = trig_chan is not None
    increment = 0.05
    in_ptr, out_ptr, frame_idx = 0, 0, 0

    while in_ptr + window_size <= len(chan_data):
        frame = chan_data[in_ptr : in_ptr + window_size] * win
        folded = np.zeros(fft_size, dtype=np.float32)
        curr_time = in_ptr % fft_size
        for idx in range(window_size):
            folded[curr_time] += frame[idx]
            curr_time = (curr_time + 1) % fft_size

        spectrum = fft.rfft(folded)
        magnitude, phase = np.abs(spectrum), np.angle(spectrum)
        relative_thresh = threshold * np.max(magnitude)

        _update_factors(
            cur_fac,
            magnitude,
            trig_ref,
            avg_frames,
            relative_thresh,
            threshold,
            dyn_type,
            factor,
            low_band,
            high_band,
            average,
            relative,
            trig_chan_present,
            increment,
            frame_idx,
        )

        if group:
            _apply_third_octave_grouping(cur_fac, half_points)

        _apply_gain_modifications(
            magnitude,
            cur_fac,
            trig_ref,
            relative_thresh,
            threshold,
            dyn_type,
            low_band,
            high_band,
            relative,
            trig_chan_present,
        )

        synth_folded = fft.irfft(magnitude * np.exp(1j * phase), n=fft_size)
        curr_out_time = out_ptr % fft_size
        for idx in range(window_size):
            out_buf[out_ptr + idx] += synth_folded[curr_out_time] * win[idx]
            curr_out_time = (curr_out_time + 1) % fft_size

        in_ptr += decimation
        out_ptr += decimation
        frame_idx = (frame_idx + 1) % 4

    return out_buf[:out_ptr]


def dynamics(
    in_path,
    out_path,
    dyn_type="gate",
    threshold_db=-40.0,
    factor=0.01,
    low_band=0,
    high_band=None,
    average=False,
    group=False,
    relative=False,
    trigger_path=None,
):
    data, sr = read_audio(in_path)
    fft_size, overlap = 1024, 4
    decimation, half_points = fft_size // overlap, fft_size // 2

    if high_band is None:
        high_band = half_points

    win = _prepare_dynamics_window(fft_size)

    trig_data = None
    if trigger_path and Path(trigger_path).exists():
        trig_data, _ = read_audio(trigger_path)

    threshold = 10.0 ** (threshold_db / 20.0)
    out_chans = []

    for chan in range(data.shape[1]):
        chan_data = data[:, chan]
        trig_chan = (
            trig_data[:, chan if chan < trig_data.shape[1] else 0]
            if trig_data is not None
            else None
        )
        out_chans.append(
            _process_dynamics_channel(
                chan_data,
                trig_chan,
                win,
                fft_size,
                decimation,
                half_points,
                threshold,
                dyn_type,
                factor,
                low_band,
                high_band,
                average,
                group,
                relative,
            )
        )

    out_samples = np.column_stack(out_chans)
    out_samples = normalize_audio(out_samples)

    write_audio(out_path, out_samples, sr)
