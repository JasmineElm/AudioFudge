from __future__ import annotations

import os
import random
import shutil
import sys
import tempfile
from math import gcd
from pathlib import Path
from typing import Any

import click
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from audiofudge import dsp_modules as dsp
from audiofudge.tui import ALGORITHMS, CATEGORIES

from .logger import echo


def _ensure_finite_audio(path):
    """
    Rewrites audio in-place if it contains NaN/Inf samples.
    Returns True when a rewrite occurred.
    """
    data, sr = dsp.read_audio(path)
    if np.isfinite(data).all():
        return False
    cleaned = np.nan_to_num(data, nan=0.0, posinf=1.0, neginf=-1.0)
    cleaned = np.clip(cleaned, -1.0, 1.0).astype(np.float32, copy=False)
    dsp.write_audio(path, cleaned, sr)
    return True


def get_eligible_algorithms(allowed_categories=None):
    """
    Returns a dictionary of algorithms from ALGORITHMS that:
    1. Are not excluded by user rules (image2sound2image, mono2stereo, stereo2mono, fracture)
    2. Do not require a second input file (like convolve, mutate, ringmod, combines, multiply, stitch)
    3. Do not split outputs into multiple files (like combsplit, split_real_imag)
    """
    eligible = {}
    excluded_keys = {
        "autofudge",
        "image2sound2image",
        "mono2stereo",
        "stereo2mono",
        "fracture",
        "mammut_combsplit",
        "mammut_split_real_imag",
        "sox_noiseprof",
        "sox_noisered",
    }

    # Map algorithms to their categories
    algo_to_category = {}
    for cat_name, cat_algos in CATEGORIES:
        for algo in cat_algos:
            algo_to_category[algo] = cat_name

    for key, info in ALGORITHMS.items():
        if key in excluded_keys:
            continue

        if allowed_categories is not None:
            cat = algo_to_category.get(key)
            if cat and cat not in allowed_categories:
                continue

        # Skip algorithms requiring secondary files
        has_required_file = False
        for p in info.get("params", []):
            if p["type"] == "file" and p["name"] in (
                "filter_file",
                "target_file",
                "modulator_file",
                "multiply_file",
                "file_b",
            ):
                has_required_file = True
                break
        if not has_required_file:
            eligible[key] = info
    return eligible


_INT_CHOICE_PARAMS = (
    "fft_size",
    "overlap",
    "lifter_coeff",
    "heads",
    "target_bit_depth",
)

_FLOAT_PARAM_RANGES: dict[str, tuple[float, float]] = {
    "stretch": (0.3, 3.0),
    "stretch_ratio": (0.3, 3.0),
    "stretch_exponent": (0.7, 1.5),
    "shift": (-12.0, 12.0),
    "pitch_shift": (-12.0, 12.0),
    "feedback": (0.0, 85.0),
    "gate_thresh": (-80.0, -15.0),
    "gate_thresh_db": (-80.0, -15.0),
    "threshold_db": (-80.0, -15.0),
    "threshold_level": (0.0, 0.1),
    "wobble_freq": (0.0, 10.0),
    "wobble_amp": (0.0, 0.3),
    "density": (5.0, 40.0),
    "grain_dur": (0.05, 0.3),
    "grain_size": (0.05, 0.3),
    "grain_size_var": (0.0, 0.5),
    "grain_start_var": (0.0, 0.5),
    "time_var": (0.0, 0.5),
    "pitch_var": (0.0, 0.5),
    "pan_var": (0.0, 0.5),
    "filter_freq": (300.0, 4000.0),
    "resonance": (0.0, 80.0),
    "width": (0.0, 2.0),
    "phase_random": (0.0, 0.4),
    "phase_scale": (0.5, 1.5),
    "phase_shift": (0.0, 3.14159),
    "blockswap_size": (0.0, 20.0),
    "gain_multiplier": (0.8, 1.2),
}

_ENVELOPE_SHAPES = (
    "sine",
    "parabolic",
    "linear_rise",
    "linear_fall",
    "random",
    "flat",
    "exponential_decay",
    "exponential_rise",
    "sigmoid",
    "logarithmic",
    "triangle",
    "bounce",
)

_ENVELOPE_PARAM_RANGES: dict[str, tuple[float, float]] = {
    "width": (0.0, 2.0),
    "shift": (-12.0, 12.0),
    "omega": (0.0, 1.0),
    "morph": (0.0, 1.0),
    "gain": (-18.0, 6.0),
    "cutoff": (200.0, 4000.0),
    "resonance": (0.0, 0.95),
}


def _randomize_choice_param(param_meta: dict[str, Any]) -> Any:
    """Randomize a choice parameter."""
    p_name = param_meta["name"]
    val = random.choice(param_meta["choices"])
    if p_name == "target_bit_depth" and val == "highest":
        return None
    if p_name in _INT_CHOICE_PARAMS and val is not None:
        return int(val)
    return val


def _randomize_int_param(param_meta: dict[str, Any]) -> Any:
    """Randomize an integer parameter."""
    p_name = param_meta["name"]
    if p_name in ("seed", "size_seed"):
        return random.choice([None, random.randint(1, 1000)])
    fixed_ranges = {
        "swap_blocks": (0, 10),
        "blockswap_swaps": (0, 100),
        "dobler": (0, 1),
    }
    if p_name in fixed_ranges:
        low, high = fixed_ranges[p_name]
        return random.randint(low, high)
    default_val = param_meta.get("default", 1)
    if default_val >= 0:
        return random.randint(max(1, int(default_val / 2)), int(default_val * 2) + 2)
    return random.randint(int(default_val * 2) - 2, min(-1, int(default_val / 2)))


def _randomize_float_param(param_meta: dict[str, Any]) -> float | None:
    """Randomize a float parameter using musical ranges when known."""
    p_name = param_meta["name"]
    if p_name == "mirror_freq":
        return random.choice([0.0, random.uniform(5000.0, 15000.0)])
    if p_name in _FLOAT_PARAM_RANGES:
        low, high = _FLOAT_PARAM_RANGES[p_name]
        return random.uniform(low, high)
    default_val = param_meta.get("default", 0.0)
    if default_val is None:
        return None
    if default_val == 0.0:
        return random.uniform(-1.0, 1.0)
    return random.uniform(0.5 * default_val, 1.5 * default_val)


def _randomize_str_param(param_meta: dict[str, Any]) -> Any:
    """Randomize a string-typed parameter."""
    p_name = param_meta["name"]
    if p_name == "harmonics":
        return [0.0] + [
            float(random.randint(-60, -6)) for _ in range(random.randint(1, 5))
        ]
    if p_name == "high_band":
        return random.choice([None, random.randint(10, 500)])
    if p_name == "target_sr":
        return random.choice([None, 44100, 48000, 22050])
    return param_meta.get("default", "")


def _randomize_envelope_param(param_meta: dict[str, Any]) -> tuple[str, float]:
    """Randomize an envelope (shape, value) parameter tuple."""
    shape = random.choice(_ENVELOPE_SHAPES)
    p_name = param_meta["name"]
    if p_name in _ENVELOPE_PARAM_RANGES:
        low, high = _ENVELOPE_PARAM_RANGES[p_name]
        return (shape, random.uniform(low, high))
    return (shape, float(param_meta.get("default", 0.5)))


_PARAM_RANDOMIZERS = {
    "file": lambda _meta: "",
    "bool": lambda _meta: random.choice([True, False]),
    "choice": _randomize_choice_param,
    "int": _randomize_int_param,
    "float": _randomize_float_param,
    "str": _randomize_str_param,
    "envelope": _randomize_envelope_param,
}


def randomize_params(algo_key, params_meta):
    """
    Generates a randomized dictionary of parameter values matching the type schema.
    """
    args = {}
    for p in params_meta:
        param_key = p.get("param_map", p["name"])
        randomizer = _PARAM_RANDOMIZERS.get(p["type"])
        if randomizer is not None:
            args[param_key] = randomizer(p)
    return args


def stitch_files(file_paths, output_path):
    """
    Stitches multiple audio files sequentially by concatenating them as float32 numpy arrays.
    Resolves channel count and sample rate mismatches.
    """
    if not file_paths:
        raise ValueError("No files to stitch.")

    # Read metadata to find maximum sample rate and channel count
    max_sr = 0
    max_ch = 0
    for path in file_paths:
        info = sf.info(path)
        max_sr = max(max_sr, info.samplerate)
        max_ch = max(max_ch, info.channels)

    ext = Path(output_path).suffix.lower()
    if ext == ".flac" and max_sr > 65535:
        max_sr = 65535

    arrays = []
    for path in file_paths:
        data, sr = dsp.read_audio(path)
        # Resample if sample rate doesn't match
        if sr != max_sr:
            ratio_gcd = gcd(sr, max_sr)
            up = max_sr // ratio_gcd
            down = sr // ratio_gcd
            data = resample_poly(data, up, down, axis=0)

        # Convert mono to stereo if channel counts don't match
        ch = data.shape[1]
        if ch != max_ch:
            if max_ch == 2 and ch == 1:
                data = np.hstack([data, data])
            elif max_ch == 1 and ch == 2:
                data = np.mean(data, axis=1, keepdims=True)

        arrays.append(data)

    final_data = np.vstack(arrays)
    dsp.write_audio(output_path, final_data, max_sr)


def _format_params_for_log(params: dict[str, Any]) -> dict[str, str]:
    """Format randomized parameter values for readable CLI output."""
    formatted: dict[str, str] = {}
    for key, value in params.items():
        if isinstance(value, tuple):
            formatted[key] = f"{value[0]}:{value[1]:.3f}"
        elif isinstance(value, float):
            formatted[key] = f"{value:.3f}"
        else:
            formatted[key] = str(value)
    return formatted


def _parse_length_param(
    length_ms: Any, min_chunk_ms: float, actual_percent: bool
) -> Any:
    """Resolve and log the fracture length parameter."""
    if length_ms == "random":
        length_val = random.uniform(min_chunk_ms, max(min_chunk_ms * 2.0, 1500.0))
        shape = random.choice(
            ["sine", "parabolic", "linear_rise", "linear_fall", "flat"]
        )
        echo(f"Fracturing file by length: {shape}:{length_val:.1f}ms")
        return (shape, length_val)

    if isinstance(length_ms, str) and ":" in length_ms:
        parts = length_ms.split(":")
        length_param: Any = (parts[0], float(parts[1]))
    else:
        try:
            length_param = float(length_ms)
        except ValueError:
            length_param = length_ms
    echo(f"Fracturing file by length: {length_param} (percent: {actual_percent})")
    return length_param


def _resolve_fracture_settings(
    input_path: str,
    split_by: str,
    length_ms: Any,
    percent: Any,
    threshold_db: Any,
) -> tuple[str, Any, bool, float]:
    """Determine fracture mode, length, percent flag, and threshold dB."""
    input_file_duration = sf.info(input_path).duration
    min_chunk_ms = max(300.0, (input_file_duration * 1000.0) / 30)

    actual_split_by = (
        random.choice(["length", "threshold", "vad"])
        if split_by == "random"
        else split_by
    )
    if percent == "random":
        actual_percent = random.choice([True, False])
    else:
        actual_percent = percent == "true"

    actual_threshold_db = (
        random.uniform(-45.0, -30.0)
        if threshold_db == "random"
        else float(threshold_db)
    )

    if actual_split_by == "length":
        length_param = _parse_length_param(length_ms, min_chunk_ms, actual_percent)
    else:
        length_param = 1000.0
        mode_label = "silence" if actual_split_by == "threshold" else "VAD"
        echo(f"Fracturing file by {mode_label} threshold: {actual_threshold_db:.1f}dB")

    return actual_split_by, length_param, actual_percent, actual_threshold_db


def _reorder_chunks(processed_chunks: list[str], stitch_mode: str) -> list[str]:
    """Reorder fractured chunks according to the selected stitch mode."""
    if stitch_mode == "arbitrary":
        echo("\nStitching chunks back together in arbitrary (shuffled) order...")
        random.shuffle(processed_chunks)
        return processed_chunks
    if stitch_mode == "reverse":
        echo("\nStitching chunks back together in reverse order...")
        processed_chunks.reverse()
        return processed_chunks
    if stitch_mode in ("outside-in", "inside-out"):
        echo(f"\nStitching chunks back together {stitch_mode}...")
        n = len(processed_chunks)
        reordered: list[str] = []
        for i in range((n + 1) // 2):
            reordered.append(processed_chunks[i])
            if i != n - 1 - i:
                reordered.append(processed_chunks[n - 1 - i])
        return reordered[::-1] if stitch_mode == "inside-out" else reordered
    echo("\nStitching chunks back together in original sequence...")
    return processed_chunks


def _apply_random_step(
    current_input: str,
    step_output: str,
    eligible: dict[str, Any],
    eligible_keys: list[str],
    step_index: int,
    total_steps: int,
    is_chunk: bool,
) -> str:
    """Apply one randomly selected DSP algorithm to an audio file."""
    algo_key = random.choice(eligible_keys)
    algo_info = eligible[algo_key]
    title = algo_info["title"]
    func = algo_info["func"]
    if isinstance(func, str):
        func = getattr(dsp, func)

    params = randomize_params(algo_key, algo_info.get("params", []))
    formatted_params = _format_params_for_log(params)
    indent = "    " if is_chunk else "  "
    if is_chunk:
        echo(f"  (Step {step_index + 1}/{total_steps}) {title}: {formatted_params}")
    else:
        echo(f"\n[Step {step_index + 1}/{total_steps}] Applying: {title} ({algo_key})")
        echo(f"  Parameters: {formatted_params}")

    func_args = {"in_path": current_input, "out_path": step_output, **params}
    if _ensure_finite_audio(current_input):
        echo(f"{indent}Sanitized non-finite samples in input before processing.")
    try:
        func(**func_args)
        if _ensure_finite_audio(step_output):
            echo(f"{indent}Sanitized non-finite samples in output after processing.")
        return step_output
    except (ValueError, RuntimeError, OSError) as e:
        echo(f"{indent}[Skipped] {algo_key} failed: {e}", err=True)
        return current_input


def _run_fracture_pipeline(
    input_path: str,
    output_path: str,
    min_fx: int,
    max_fx: int,
    stitch_mode: str,
    split_by: str,
    length_ms: Any,
    percent: Any,
    threshold_db: Any,
    start_time: Any,
    duration: Any,
    eligible: dict[str, Any],
    eligible_keys: list[str],
    temp_dirs_to_clean: list[str],
) -> None:
    """Fracture input into chunks, apply random DSP per chunk, and stitch back."""
    temp_dir = tempfile.mkdtemp()
    temp_dirs_to_clean.append(temp_dir)
    actual_split_by, length_param, actual_percent, actual_threshold_db = (
        _resolve_fracture_settings(
            input_path, split_by, length_ms, percent, threshold_db
        )
    )

    temp_dir_path = Path(temp_dir)
    dsp.fracture(
        input_path,
        str(temp_dir_path / "chunk.wav"),
        split_by=actual_split_by,
        length_ms=length_param,
        percent=actual_percent,
        threshold_db=actual_threshold_db,
        start_time=start_time,
        duration=duration,
    )

    chunks = sorted(
        str(chunk_file)
        for chunk_file in temp_dir_path.iterdir()
        if chunk_file.name.startswith("chunk") and chunk_file.suffix == ".wav"
    )
    if not chunks:
        raise RuntimeError("No audio chunks were generated by fracture.")
    echo(f"Generated {len(chunks)} audio chunks.")

    processed_chunks: list[str] = []
    for idx, chunk in enumerate(chunks):
        num_steps = random.randint(min_fx, max_fx)
        if num_steps == 0:
            echo(
                f"\n[Chunk {idx + 1}/{len(chunks)}] Keeping original chunk (0 functions)"
            )
            processed_chunks.append(chunk)
            continue
        echo(
            f"\n[Chunk {idx + 1}/{len(chunks)}] Applying {num_steps} random functions:"
        )
        current_input = chunk
        for step in range(num_steps):
            fd, step_output = tempfile.mkstemp(suffix=".wav", dir=temp_dir)
            os.close(fd)
            current_input = _apply_random_step(
                current_input,
                step_output,
                eligible,
                eligible_keys,
                step,
                num_steps,
                True,
            )
        processed_chunks.append(current_input)

    ordered_chunks = _reorder_chunks(processed_chunks, stitch_mode)
    stitch_files(ordered_chunks, output_path)
    echo(f"\nSuccess! Final processed file written to {output_path}")


def _run_sequential_pipeline(
    input_path: str,
    output_path: str,
    steps: int | None,
    min_fx: int,
    max_fx: int,
    eligible: dict[str, Any],
    eligible_keys: list[str],
) -> None:
    """Apply a sequential chain of random DSP algorithms to the whole file."""
    total_steps = random.randint(min_fx, max_fx) if steps is None else steps
    echo(f"Steps:  {total_steps}")
    current_input = input_path

    for idx in range(total_steps):
        if idx == total_steps - 1:
            step_output = output_path
        else:
            fd, step_output = tempfile.mkstemp(suffix=".wav")
            os.close(fd)
        current_input = _apply_random_step(
            current_input, step_output, eligible, eligible_keys, idx, total_steps, False
        )

    echo(f"\nSuccess! Final processed file written to {output_path}")


def main(
    input_path,
    output_path,
    steps,
    min_fx,
    max_fx,
    seed,
    enable_fracture,
    stitch_mode,
    split_by,
    length_ms,
    percent,
    threshold_db,
    start_time,
    duration,
    allowed_categories=None,
):
    """
    Autofudge sequential random DSP processor.
    Selects algorithms randomly, randomizes parameters (including envelopes),
    and chains them sequentially.
    """
    if steps is not None:
        min_fx = steps
        max_fx = steps

    if min_fx > max_fx:
        raise click.BadParameter("min-fx cannot be greater than max-fx")

    if seed is not None:
        random.seed(seed)

    echo("--- AutoFudge Random DSP Pipeline ---")
    echo(f"Input:  {input_path}")
    echo(f"Output: {output_path}")
    if seed is not None:
        echo(f"Seed:   {seed}")
    mode_desc = (
        f"Fracturing Enabled (Stitch: {stitch_mode})"
        if enable_fracture
        else "Standard Sequential Pipeline"
    )
    echo(f"Mode:   {mode_desc}")

    eligible = get_eligible_algorithms(allowed_categories)
    eligible_keys = list(eligible.keys())
    temp_dirs_to_clean: list[str] = []

    try:
        if enable_fracture:
            _run_fracture_pipeline(
                input_path,
                output_path,
                min_fx,
                max_fx,
                stitch_mode,
                split_by,
                length_ms,
                percent,
                threshold_db,
                start_time,
                duration,
                eligible,
                eligible_keys,
                temp_dirs_to_clean,
            )
        else:
            _run_sequential_pipeline(
                input_path,
                output_path,
                steps,
                min_fx,
                max_fx,
                eligible,
                eligible_keys,
            )
    except (ValueError, RuntimeError, OSError) as e:
        import traceback

        traceback.print_exc()
        echo(f"\nError during AutoFudge processing: {e}", err=True)
        sys.exit(1)
    finally:
        for temp_dir in temp_dirs_to_clean:
            if Path(temp_dir).exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
