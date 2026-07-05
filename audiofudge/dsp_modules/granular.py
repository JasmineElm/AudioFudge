"""DSP module for Granular."""

from typing import Literal, Optional, Tuple, Union
import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .utils import normalize_audio


def _prepare_granular_envelopes(
    out_samples,
    grain_length_ms,
    density,
    jitter_ms,
    pitch_range,
    time_stretch,
    reverse_prob,
    pan_spread,
):
    return (
        parse_envelope(grain_length_ms, out_samples, default_val=50.0),
        parse_envelope(density, out_samples, default_val=20.0),
        parse_envelope(jitter_ms, out_samples, default_val=0.0),
        parse_envelope(pitch_range, out_samples, default_val=0.0),
        parse_envelope(time_stretch, out_samples, default_val=1.0),
        parse_envelope(reverse_prob, out_samples, default_val=0.0),
        parse_envelope(pan_spread, out_samples, default_val=0.0),
    )


def _calculate_read_start(
    read_ptr_base, nsamples, position_distribution, jitter_samples
):
    wrapped_read_ptr = read_ptr_base % nsamples
    if position_distribution == "gaussian":
        jitter = np.random.randn() * (jitter_samples / 3.0)
    else:
        jitter = (np.random.rand() * 2 - 1) * jitter_samples
    return int(wrapped_read_ptr + jitter)


def _find_zero_crossing(data, read_start, sr, nsamples):
    search_radius = int(0.005 * sr)
    search_start, search_end = (
        max(0, read_start - search_radius),
        min(nsamples - 1, read_start + search_radius),
    )
    best_crossing, min_dist = read_start, float("inf")

    for i in range(search_start, search_end):
        if data[i, 0] <= 0 and data[i + 1, 0] > 0:
            dist = abs(i - read_start)
            if dist < min_dist:
                min_dist, best_crossing = dist, i

    return best_crossing if min_dist != float("inf") else read_start


def _read_pitch_shifted_grain(
    data,
    safe_read_start,
    safe_read_end,
    pitch_ratio,
    grain_length_samples,
    nchans,
    g_rev,
):
    actual_read_len = safe_read_end - safe_read_start
    if actual_read_len <= 1:
        return None

    grain_source = data[safe_read_start:safe_read_end]
    if g_rev > 0 and np.random.rand() < g_rev:
        grain_source = grain_source[::-1]

    if pitch_ratio != 1.0:
        x_old, x_new = (
            np.linspace(0, 1, actual_read_len),
            np.linspace(0, 1, grain_length_samples),
        )
        grain = np.zeros((grain_length_samples, nchans), dtype=np.float32)
        for ch in range(nchans):
            grain[:, ch] = np.interp(x_new, x_old, grain_source[:, ch])
    else:
        grain = np.zeros((grain_length_samples, nchans), dtype=np.float32)
        copy_len = min(grain_length_samples, actual_read_len)
        grain[:copy_len] = grain_source[:copy_len]

    return grain * np.hanning(grain_length_samples)[:, np.newaxis]


def _pan_and_mix_grain(
    out_data, grain, write_ptr, safe_write_end, nchans, out_chans, g_pan
):
    mix_len = safe_write_end - write_ptr
    if mix_len <= 0:
        return

    if nchans == 1 and out_chans == 2:
        p = 0.5 + (np.random.rand() - 0.5) * g_pan if g_pan > 0 else 0.5
        gl, gr = np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)
        out_data[write_ptr:safe_write_end, 0] += grain[:mix_len, 0] * gl
        out_data[write_ptr:safe_write_end, 1] += grain[:mix_len, 0] * gr
    else:
        out_data[write_ptr:safe_write_end] += grain[:mix_len]


def granular_synth(
    in_path: str,
    out_path: str,
    grain_length_ms: Union[float, Tuple[str, float], str] = 50.0,
    density: Union[float, Tuple[str, float], str] = 20.0,
    jitter_ms: Union[float, Tuple[str, float], str] = 0.0,
    position_distribution: Literal["uniform", "gaussian"] = "uniform",
    pitch_range: Union[float, Tuple[str, float], str] = 0.0,
    time_stretch: Union[float, Tuple[str, float], str] = 1.0,
    reverse_prob: Union[float, Tuple[str, float], str] = 0.0,
    pan_spread: Union[float, Tuple[str, float], str] = 0.0,
    cross_correlation: bool = False,
    normalize: bool = False,
    output_length_s: Optional[float] = None,
):
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    out_samples = (
        int(output_length_s * sr)
        if output_length_s and output_length_s > 0
        else max(
            1,
            int(
                (nsamples / sr)
                * np.mean(parse_envelope(time_stretch, 100, default_val=1.0))
                * sr
            ),
        )
    )
    env_glen, env_dens, env_jit, env_pitch, env_stretch, env_rev, env_pan = (
        _prepare_granular_envelopes(
            out_samples,
            grain_length_ms,
            density,
            jitter_ms,
            pitch_range,
            time_stretch,
            reverse_prob,
            pan_spread,
        )
    )

    out_chans = 2 if (nchans == 1 and np.max(env_pan) > 0) else nchans
    out_data = np.zeros((out_samples, out_chans), dtype=np.float32)

    write_ptr, read_ptr_base = 0, 0.0

    while write_ptr < out_samples:
        idx = write_ptr
        g_dens = max(1.0, env_dens[idx])
        grain_len_samples = max(2, int((env_glen[idx] / 1000.0) * sr))
        hop_out_samples = max(1, int(sr / g_dens))
        read_advance_ratio = 1.0 / env_stretch[idx] if env_stretch[idx] > 0.0 else 1.0

        read_start = _calculate_read_start(
            read_ptr_base, nsamples, position_distribution, (env_jit[idx] / 1000.0) * sr
        )
        if cross_correlation:
            read_start = _find_zero_crossing(data, read_start, sr, nsamples)

        pitch_ratio = 2.0 ** (
            ((np.random.rand() * 2 - 1) * env_pitch[idx]) / 12.0
            if env_pitch[idx] > 0.0
            else 0.0
        )
        read_length_samples = int(grain_len_samples * pitch_ratio)

        safe_read_start, safe_read_end = (
            max(0, min(read_start, nsamples - 1)),
            min(max(0, min(read_start, nsamples - 1)) + read_length_samples, nsamples),
        )

        grain = _read_pitch_shifted_grain(
            data,
            safe_read_start,
            safe_read_end,
            pitch_ratio,
            grain_len_samples,
            nchans,
            env_rev[idx],
        )
        if grain is not None:
            _pan_and_mix_grain(
                out_data,
                grain,
                write_ptr,
                min(write_ptr + grain_len_samples, out_samples),
                nchans,
                out_chans,
                env_pan[idx],
            )

        write_ptr += hop_out_samples
        read_ptr_base += hop_out_samples * read_advance_ratio

    if normalize:
        out_data = normalize_audio(out_data)

    write_audio(out_path, out_data, sr)
