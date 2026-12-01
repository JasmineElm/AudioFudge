"""DSP module for Stitch."""

from pathlib import Path

import numpy as np
import scipy.signal
import soundfile as sf

from .io import read_audio


def _get_bit_depth(subtype):
    subtype = subtype.upper()
    if "16" in subtype:
        return 16
    if "24" in subtype:
        return 24
    if "32" in subtype:
        return 32
    if "8" in subtype:
        return 8
    if "FLOAT" in subtype:
        return 32
    if "DOUBLE" in subtype:
        return 64
    return 16


def _determine_target_params(info_a, info_b, target_sr, target_bit_depth):
    sr_a, sr_b = info_a.samplerate, info_b.samplerate
    final_sr = (
        int(target_sr)
        if target_sr is not None and int(target_sr) > 0
        else max(sr_a, sr_b)
    )

    bd_a, bd_b = _get_bit_depth(info_a.subtype), _get_bit_depth(info_b.subtype)
    final_bd = (
        int(target_bit_depth)
        if target_bit_depth is not None and int(target_bit_depth) > 0
        else max(bd_a, bd_b)
    )

    return sr_a, sr_b, final_sr, final_bd


def _read_and_pad_audio(in_path_a, in_path_b):
    data_a, _ = read_audio(in_path_a)
    data_b, _ = read_audio(in_path_b)

    final_ch = max(data_a.shape[1], data_b.shape[1])
    data_a = (
        np.repeat(data_a, final_ch, axis=1) if data_a.shape[1] < final_ch else data_a
    )
    data_b = (
        np.repeat(data_b, final_ch, axis=1) if data_b.shape[1] < final_ch else data_b
    )

    return data_a, data_b, final_ch


def _resample_audio(data, orig_sr, final_sr, final_ch):
    if orig_sr == final_sr:
        return data

    num_samples = round(len(data) * final_sr / orig_sr)
    if num_samples > 0:
        return np.asarray(scipy.signal.resample(data, num_samples, axis=0)).astype(
            np.float32
        )
    return np.zeros((0, final_ch), dtype=np.float32)


def _apply_crossfade(data_a, data_b, overlap_samples, fade_type):
    if overlap_samples <= 0:
        return np.concatenate([data_a, data_b], axis=0)

    non_overlap_a, overlap_a = (
        data_a[:-overlap_samples, :],
        data_a[-overlap_samples:, :],
    )
    overlap_b, non_overlap_b = data_b[:overlap_samples, :], data_b[overlap_samples:, :]

    x = np.linspace(0, 1, overlap_samples)
    if fade_type == "triangular":
        fade_in, fade_out = x, 1.0 - x
    elif fade_type == "cosine_4":
        fade_in, fade_out = np.sin(x * np.pi / 2.0), np.cos(x * np.pi / 2.0)
    else:
        fade_in = 0.5 - 0.5 * np.cos(x * np.pi)
        fade_out = 1.0 - fade_in

    overlap_combined = (
        overlap_a * fade_out[:, np.newaxis] + overlap_b * fade_in[:, np.newaxis]
    )
    return np.concatenate([non_overlap_a, overlap_combined, non_overlap_b], axis=0)


def stitch(
    in_path_a,
    in_path_b,
    out_path,
    target_sr=None,
    target_bit_depth=None,
    fade_ms=0.0,
    fade_type="cosine_2",
):
    info_a, info_b = sf.info(in_path_a), sf.info(in_path_b)
    sr_a, sr_b, final_sr, final_bd = _determine_target_params(
        info_a, info_b, target_sr, target_bit_depth
    )

    data_a, data_b, final_ch = _read_and_pad_audio(in_path_a, in_path_b)
    data_a = _resample_audio(data_a, sr_a, final_sr, final_ch)
    data_b = _resample_audio(data_b, sr_b, final_sr, final_ch)

    overlap_samples = min(int((fade_ms / 1000.0) * final_sr), len(data_a), len(data_b))
    stitched_data = _apply_crossfade(data_a, data_b, overlap_samples, fade_type)

    out_subtype = {8: "PCM_U8", 16: "PCM_16", 24: "PCM_24", 32: "FLOAT"}.get(
        final_bd, "FLOAT"
    )
    ext = Path(out_path).suffix.lower()
    sf.write(
        out_path,
        stitched_data,
        final_sr,
        subtype=out_subtype,
        format="AIFF" if ext in (".aiff", ".aif") else None,
    )
