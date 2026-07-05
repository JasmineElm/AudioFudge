"""DSP module for Fracture."""

from pathlib import Path

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .sox_utils import detect_vad_segments


def fracture(
    in_path,
    out_path,
    split_by="length",
    length_ms=1000.0,
    percent=False,
    threshold_db=-40.0,
    start_time=0.0,
    duration=None,
):
    """
    Splits an audio file into multiple output files based on a fixed length, a silence threshold,
    or voice activity detection (VAD). Supports optional start_time and duration pre-trimming.
    When percent=True and split_by="length", length_ms is treated as a percentage of file length.
    """
    data, sr = read_audio(in_path)
    nsamples = data.shape[0]

    # Pre-trimming logic (trim)
    if start_time > 0.0 or (duration is not None and duration > 0.0):
        start_samp = int(start_time * sr)
        if duration is not None and duration > 0.0:
            end_samp = start_samp + int(duration * sr)
        else:
            end_samp = nsamples
        start_samp = max(0, min(nsamples, start_samp))
        end_samp = max(0, min(nsamples, end_samp))
        data = data[start_samp:end_samp]
        nsamples = data.shape[0]

    out_path_obj = Path(out_path)
    parent_dir = out_path_obj.parent
    base_name = out_path_obj.stem
    ext = out_path_obj.suffix

    if split_by == "length":
        is_percent = bool(percent)
        # Backward compatibility: explicit percent suffix still opts into percent mode.
        if isinstance(length_ms, str) and "%" in length_ms:
            is_percent = True
            length_ms = length_ms.replace("%", "")

        length_env = parse_envelope(length_ms, nsamples, default_val=1000.0)

        chunks = []
        curr_pos = 0
        while curr_pos < nsamples:
            length_val = length_env[curr_pos]
            if is_percent:
                chunk_samples = int((length_val / 100.0) * nsamples)
            else:
                chunk_samples = int((length_val / 1000.0) * sr)

            if chunk_samples <= 0:
                chunk_samples = nsamples - curr_pos

            end_pos = min(nsamples, curr_pos + chunk_samples)
            chunks.append((curr_pos, end_pos))
            curr_pos = end_pos

        num_files = len(chunks)
        w = len(str(num_files))

        for i, (start, end) in enumerate(chunks):
            chunk_data = data[start:end, :]
            chunk_name = f"{base_name}_{i + 1:0{w}d}{ext}"
            chunk_path = parent_dir / chunk_name
            write_audio(str(chunk_path), chunk_data, sr)

    elif split_by == "vad":
        segments = detect_vad_segments(data, sr, threshold_db=threshold_db)
        if len(segments) == 0:
            num_files = 1
            w = 1
            chunk_name = f"{base_name}_1{ext}"
            chunk_path = parent_dir / chunk_name
            write_audio(str(chunk_path), data, sr)
        else:
            num_files = len(segments)
            w = len(str(num_files))
            for i, (start, end) in enumerate(segments):
                min_len = int(0.15 * sr)
                if end - start < min_len:
                    end = min(nsamples, start + min_len)
                chunk_data = data[start:end, :]
                chunk_name = f"{base_name}_{i + 1:0{w}d}{ext}"
                chunk_path = parent_dir / chunk_name
                write_audio(str(chunk_path), chunk_data, sr)

    else:  # "threshold"
        thresh = 10.0 ** (threshold_db / 20.0)

        block_size = int(0.05 * sr)
        if block_size <= 0:
            block_size = 1

        num_blocks = int(np.ceil(nsamples / block_size))
        active_mask = np.zeros(num_blocks, dtype=bool)

        for b in range(num_blocks):
            start = b * block_size
            end = min(nsamples, start + block_size)
            block_data = data[start:end, :]
            if len(block_data) > 0:
                level = np.max(np.abs(block_data))
                active_mask[b] = level >= thresh

        segments = []
        in_segment = False
        seg_start = 0

        for b in range(num_blocks):
            if active_mask[b] and not in_segment:
                seg_start = b
                in_segment = True
            elif not active_mask[b] and in_segment:
                segments.append((seg_start, b - 1))
                in_segment = False

        if in_segment:
            segments.append((seg_start, num_blocks - 1))

        if len(segments) == 0:
            num_files = 1
            w = 1
            chunk_name = f"{base_name}_1{ext}"
            chunk_path = parent_dir / chunk_name
            write_audio(str(chunk_path), data, sr)
        else:
            num_files = len(segments)
            w = len(str(num_files))
            for i, (start_b, end_b) in enumerate(segments):
                start = start_b * block_size
                end = min(nsamples, (end_b + 1) * block_size)
                min_len = int(0.15 * sr)
                if end - start < min_len:
                    end = min(nsamples, start + min_len)
                chunk_data = data[start:end, :]

                chunk_name = f"{base_name}_{i + 1:0{w}d}{ext}"
                chunk_path = parent_dir / chunk_name
                write_audio(str(chunk_path), chunk_data, sr)
